"""Trace mesh/plane intersections on evaluated poses. Coordinates are in mm."""
import os,sys,json
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
R=Path(__file__).resolve().parents[1]
U=R/'Temp'
FRAMES=(171,1,13,37,85,120,130)
PARTS={'skin':['0972'],'sleeve':['0938','0939','0941','0942'],'lining':['0935','0936','0943','0974'],
       'coat':['0940'],'dress':['Dress'],'collar':['0937'],'hardware':['0955','0956']}
BOUNDS={'neck':[-130,130,-130,130],'cuff':[-155,155,-155,155],'cuffL':[-155,155,-155,155],'arm':[-100,100,-100,100],'shoulder':[-220,220,1100,1480],
        'z1240':[-660,660,-550,550],'z1180':[-660,660,-550,550]}
def cut(s,faces,group,bounds):
    # Half-open convention gives one trace when a cut goes exactly through an edge.
    z=s[:,2];positive=(z>=0.)[faces]
    active=positive.any(1)&~positive.all(1)
    f=faces[active];group=group[active]
    a=f.ravel();b=f[:,[1,2,0]].ravel()
    good=(z[a]>=0.)!=(z[b]>=0.)
    a,b=a[good],b[good]
    xy=s[a,:2]+(s[b,:2]-s[a,:2])*(z[a]/(z[a]-z[b]))[:,None]
    xy=xy.reshape(-1,2,2)
    start=xy[:,0];delta=xy[:,1]-start
    # Liang-Barsky clipping leaves open end points at the viewport boundary.
    lo=np.zeros(len(xy));hi=np.ones(len(xy));keep=np.ones(len(xy),bool)
    for i,(low,high) in enumerate([bounds[:2],bounds[2:]]):
        parallel=np.abs(delta[:,i])<1e-10
        keep&=~parallel|((start[:,i]>=low)&(start[:,i]<=high))
        den=np.where(parallel,1.,delta[:,i])
        q1=(low-start[:,i])/den;q2=(high-start[:,i])/den
        lo=np.maximum(lo,np.where(parallel,0.,np.minimum(q1,q2)))
        hi=np.minimum(hi,np.where(parallel,1.,np.maximum(q1,q2)))
    keep&=(hi-lo)*np.linalg.norm(delta,axis=1)>.0001
    pairs=np.stack([start+lo[:,None]*delta,start+hi[:,None]*delta],1)[keep]
    group=group[keep]
    return {k:pairs[group==i] for i,k in enumerate(PARTS)}
def loop_measure(seg,debug=False):
    if not len(seg):return None,None
    # Stitch cut traces before measuring, including coincident UV seam endpoints.
    points=np.round(seg.reshape(-1,2),4)
    _,ids=np.unique(points,axis=0,return_inverse=True);ids=ids.reshape(-1,2)
    parent=list(range(ids.max()+1))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for a,b in ids:parent[root(a)]=root(b)
    clusters={}
    for i,(a,b) in enumerate(ids):clusters.setdefault(root(a),[]).append(i)
    opts=[]
    for ix in clusters.values():
        q=seg[ix].reshape(-1,2);lo=q.min(0);hi=q.max(0)
        dist=np.linalg.norm((hi+lo)*.5)
        span=hi-lo;closed=not (np.bincount(ids[ix].ravel())%2).any()
        if debug:print('loop',len(ix),np.round((lo+hi)/2,2),np.round(span,2),closed)
        if closed and dist<28 and (span>=15).all() and (span<98).all():
            opts.append((dist,span))
    if not opts:return None,None
    return tuple(float(round(v,2)) for v in min(opts,key=lambda r:r[0])[1])
def one(k,folder=U,debug=False):
    ref=k in ('D','X')
    a=dict(np.load(folder/(('refs' if ref else '')+k+'.npz')))
    if not ref:nat=dict(np.load(folder/('natural'+k+'.npz')))
    lookup=np.full(len(a['part']),-1,dtype=np.int16)
    if ref:
        lookup[a['part']==9]=0;lookup[np.isin(a['part'],[10,11,12,13])]=list(PARTS).index('coat')
    else:
        names=a['ids'][a['part']]
        for i,(k0,partnames)in enumerate(PARTS.items()):lookup[np.isin(names,partnames)]=i
        if 'hidden' in a:lookup[a['hidden'][a['part']]]=-1
    def faces_for(f):
        g=lookup[f[:,0]];sel=g>=0
        assert np.all(lookup[f[sel]]==g[sel,None])
        return f[sel],g[sel]
    base=faces_for(a['f'])
    out={}
    for fr in FRAMES:
        ix=1 if fr==171 and ref else fr
        d=nat if ix==171 else a
        i=0 if ix==171 else list(d['frames']).index(ix)
        p=d['v'][i].astype('d')
        j=dict(zip(d['names'],d['joints'][i].astype('d')))
        sh=j['shoulderL'];el=j['elbowL'];axis=el-sh;axis/=np.linalg.norm(axis)
        x=np.cross(axis,[0.,1.,0.]);x/=np.linalg.norm(x)
        y=np.cross(x,axis);ctr=sh+axis*105.
        arm=(p-ctr)@np.stack([x,y,axis],1)
        v=p[:,[1,2,0]].copy();v[:,0]*=-1;v[:,2]-=sh[0]
        def cuffs(side):
            wrist=j['wrist'+side];axis=j['elbow'+side]-wrist;axis/=np.linalg.norm(axis)
            u=np.cross([0.,1.,0.],axis)
            if np.linalg.norm(u)<.001:u=np.cross([1.,0.,0.],axis)
            u/=np.linalg.norm(u);v1=np.cross(axis,u)
            return (p-wrist-(93. if side=='R' else 70.)*axis)@np.stack([u,v1,axis],1)
        transforms={'arm':arm,'cuff':cuffs('R'),'cuffL':cuffs('L'),'neck':p-[0,0,1425],'z1240':p-[0,0,1240.],'z1180':p-[0,0,1180.],'shoulder':v}
        frame=out[str(fr)]={'sourceFrame':ix,'axisCenter':ctr.round(3).tolist(),'shoulderX':round(float(sh[0]),3)}
        ff,g=base if ref or fr==171 else faces_for(np.load(U/f'tris{k}.npy',mmap_mode='r')[fr])
        for name,q in transforms.items():
            seg=cut(q,ff,g,BOUNDS[name])
            if name=='arm':
                frame['width'],frame['depth']=loop_measure(seg['skin'],debug)
            frame[name]={}
            for layer,xy in seg.items():
                rounded=xy.reshape(-1,4).round(2)
                frame[name][layer]=rounded[(rounded[:,:2]!=rounded[:,2:]).any(1)].tolist()
        print(k,fr,frame['width'],frame['depth'],sum(len(s)for s in frame['arm'].values()),flush=True)
    return out
def main():
    data={'models':{},'meta':dict(triangles='Blender evaluated triangle connectivity F001-170; natural stance and references use NPZ triangle connectivity',units='mm',bounds=BOUNDS,frames=list(FRAMES),parts=PARTS,
         reference='D and X use retargeted frame 1 for 171. PMX 9 = skin, 10 to 13 = clothing grouped as coat.',
         coordinates='Each segment is [x1,y1,x2,y2]. Positive y points up. Arm basis x = normalize((elbowL-shoulderL) cross global Y), y = x cross normalized bone, centered 105 mm along left upper arm. Horizontal cuts use world XY. Shoulder is [-Y,Z] at shoulderL.x.',
         measurement='Width/depth bound the nearest closed left-arm skin loop. Missing or open cross-sections return null. Display coordinates rounded to 0.01 mm after measurement.')}
    for k in ['P0','P1','P2','P3','D','X']:
        data['models'][k]=one(k)
    path=R/'Audit/sections.json'
    text=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    temp=path.with_suffix('.partial')
    temp.write_text(text,'utf8');os.replace(temp,path)
    print('Wrote',path,len(text),flush=True)
if __name__=='__main__':main()
