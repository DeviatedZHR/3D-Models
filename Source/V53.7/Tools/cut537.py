"""Orthographic triangle/plane intersection archive for V53.7.

Run with python -B Tools/cut537.py. No Blender or third-party plotting
dependencies. The film files store evaluated positions in mm, using the
same index map as V53.6. Intersections are computed in float64 before
rounding at the display boundary (0.01 mm). Segment connectivity is
encoded losslessly after that stage, without curve fitting or smoothing.
"""
import os,sys,json,base64,time
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.6/Tools'))
from ctx536 import k,U6,pc,scut,np
versions={'V0':'V53.6 · U1','V1':'内搭贴合','V2':'弧面重裁','V3':'减量重裁','K1':'主体迁移','K2':'衣发联动'}
# Last two fields give local chest offsets for viewing, not transforms.
poses={171:'自然垂臂',0:'A 字',37:'双臂上举',130:'交臂',140:'迈步',160:'坐姿'}
axial=[0,30,45,60,75,90,120,145,-60,-135]
heights=[1380,1340,1320,1290,1255,1220,1160,1070,940,875,745,410]
sc=100
# Individual groups permit hiding metal, overlay skirts, and the limbs
# crossing a probe independently. Skin retains the unmasked shoe interior.
def groups():
    arr={}
    used=set()
    def add(key,ids):
        keys=set(ids.split())
        assert not used.intersection(keys),keys & used
        used.update(keys);arr[key]=k.F[np.isin(k.fl,list(keys))]
    add('dress','Dress')
    add('coat','0940')
    add('lapel','0937')
    add('seam','0943')
    add('arm','0938 0939 0935 0936 0941 0942')
    add('buckle','Metal')
    add('mount','Seat Pin')
    add('bow','0948 0949 0950')
    add('skirt','Cascade Middle Turn')
    add('stock','0959 0960 0961 0962 0963 0964 0965 0966')
    add('trim','0000 0001 0002 0003 0004 0005 0006 0007 0008 0610 0611 0727 0728 0845 0846 0847 0952 0953 0954 0955 0956 0958 0974')
    add('head',k.head)
    add('plume',' '.join(sorted(set(k.ids)-used-{'0972','0973'})))
    assert used==set(k.ids)-{'0972','0973'}
    arr['short']=np.load(k.U/'shorts.npz')['f']+scut
    # Segment arms from chest by their material coordinates in the A pose.
    # The split affects probe selection only. Both use the same stroke.
    q=k.body()[k.T].mean(1)
    others=((abs(q[:,0])>134)&(q[:,2]>760)&(q[:,2]<1410)&(q[:,2]>1110)) | ((abs(q[:,0])>212)&(q[:,2]>760))
    arr['skin']=k.T[~others]+pc
    arr['limb']=k.T[others]+pc
    return arr
def section(p,t,ax,at):
    # Consistent half-open convention. A coplanar face has no unique line.
    r=p[:,ax]-at
    side=r>=0
    tests=side[t]
    keep=(tests[:,0]!=tests[:,1])|(tests[:,0]!=tests[:,2])
    if not keep.any():return ()
    tri=t[keep]
    a=tri.ravel();b=tri[:,[1,2,0]].ravel()
    mask=side[a]!=side[b]
    i=a[mask];j=b[mask]
    da=r[i];db=r[j]
    assert len(i)==2*len(tri)
    points=p[i]+(p[j]-p[i])*(da/(da-db))[:,None]
    assert np.max(abs(points[:,ax]-at))<1.e-6
    xx=-points[:,1] if ax==0 else points[:,0]
    yy=points[:,2] if ax==0 else -points[:,1]
    result=np.rint(sc*np.column_stack((xx,yy))).astype('i').reshape(-1,4)
    return result
def packed(lines):
    # Store open polylines and closed loops as streams of integer deltas.
    # Never bridge a gap or join points from different layers.
    adj={}
    for a,b,c,d in lines.tolist():
        x=(a,b);y=(c,d)
        if x==y:continue
        adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
    buf=bytearray()
    def vu(x):
        while x>127:buf.append((x&127)|128);x>>=7
        buf.append(x)
    count=0;px=py=0
    for start in sorted(adj,key=lambda x:(len(adj[x])==2,x)):
        while adj[start]:
            pts=[start];p=start
            while adj[p]:
                q=min(adj[p]);adj[p].remove(q);adj[q].remove(p)
                pts.append(q);p=q
                if len(adj[p])!=1:break
            count+=len(pts)-1;vu(len(pts))
            for x,y in pts:
                u=x-px;v=y-py
                vu(2*u if u>=0 else -2*u-1);vu(2*v if v>=0 else -2*v-1)
                px,py=x,y
    return bytes(buf),count
def build():
    start=time.perf_counter()
    path=R/'Temp'
    pool=[];lookup={};columns={};summary={}
    parts=groups()
    model=np.load(U6/'film.npy',mmap_mode='r')
    assert model.shape==(172,scut+len(np.load(k.U/'shorts.npz')['p']),3)
    base=model[0,pc:scut]
    ref=np.flatnonzero((base[:,2]>1210)&(base[:,2]<1348)&(abs(base[:,0])<80)&(base[:,1]<-35))+pc
    offsets={}
    for f in poses:
        d=np.median(model[f,ref]-model[171,ref],axis=0)
        # Only sit and stride move the entire torso down significantly.
        dz=int(np.round(d[2])) if f in (140,160) else 0
        offsets[f]=[int(np.round(-d[1])),dz]
    for ver in list(versions):
        fn=path/(ver+'.npy')
        if ver!='V0' and not fn.exists():continue
        m=model if ver=='V0' else np.load(fn,mmap_mode='r')
        assert m.shape==model.shape,(ver,m.shape)
        # The rebuilt 0940 surface has extra cross-arc vertices. Replace
        # this object only, never overlay it on the original film faces.
        coat=path/(ver+'_coat.npz')
        cp=cf=None
        if ver not in ('V0','V1') and coat.is_file():
            with np.load(coat) as q:
                cp=q['p'];cf=q['f']
            assert cp.shape[0]==cf.shape[0]==len(m) and cp.shape[-1]==cf.shape[-1]==3
            assert cf.min()>=0 and cf.max()<cp.shape[1]
        total=0;rows=columns[ver]={}
        for f in poses:
            p=m[f].astype('d')
            assert np.isfinite(p).all() and p[:,2].max()>1100,(ver,f)
            row=rows[f]={}
            cuts=[(0,x,'x'+str(x)) for x in axial]+[(2,z+offsets[f][1],'z'+str(z)) for z in heights]
            for name,t in parts.items():
                surf=p
                if name=='coat' and cp is not None:
                    surf=cp[f].astype('d')
                    t=cf[f][np.any(cf[f]!=0,axis=1)]
                    assert len(t) and np.isfinite(surf).all(),(ver,f)
                lo=surf[t.ravel()].min(0);hi=surf[t.ravel()].max(0)
                for ax,v,key in cuts:
                    r=row.setdefault(key,{})
                    if not (lo[ax]<=v<=hi[ax]):continue
                    seg=section(surf,t,ax,v)
                    if not len(seg):continue
                    payload,count=packed(seg)
                    if not count:continue
                    total+=count
                    if payload not in lookup:
                        lookup[payload]=len(pool)
                        pool.append(base64.b64encode(payload).decode('ascii'))
                    r[name]=lookup[payload]
            assert all(r for r in row.values()),(ver,f,[key for key,r in row.items() if not r])
        summary[ver]=total
        print(ver,total,'segments',len(pool),'unique paths',round(time.perf_counter()-start,2),'s',flush=True)
    data={'scale':sc,'versions':{n:versions[n] for n in columns},'poses':poses,'poseOrder':list(poses),'offset':offsets,'x':axial,'z':heights,'sections':columns,'pool':pool,'segmentCount':summary}
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    (R/'Audit/cut537.json').write_text(raw,'utf8')
    print('cuts',len(columns)*len(poses)*(len(axial)+len(heights)), 'bytes',len(raw.encode('utf8')))
if __name__=='__main__':build()
