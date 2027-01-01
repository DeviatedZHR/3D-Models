"""Fast independent all-triangle self/cross audit, in Blender world mm. No cloth dependencies."""
import os,sys,hashlib,json,argparse,time,csv
from pathlib import Path
P=Path(__file__).resolve().parent
Q=P.parent
os.environ.setdefault('NUMBA_CACHE_DIR',str(P/'cache'))
sys.path.insert(0,str(Q/'QA'))
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from geometry import skin,build_forest,refit,crossing
from numba import njit
from concurrent.futures import ThreadPoolExecutor
site=Q/'Site/assets'
pivot=np.array([b['pivot']for b in json.loads((site/'full.json').read_bytes())['rig']])
reg=['?','neck','torso','hip','armL','armR','foreL','foreR','handL','handR','thighL','thighR','shinL','shinR','footL','footR','shorts']
def sha(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read_anim(clip):
    path=next((r/(clip+'.bin') for r in [Q/'Motion',Q/'Check',Q/'Research/moves',Q/'Show'] if (r/(clip+'.bin')).is_file()),None)
    if path is None:raise FileNotFoundError('Unknown clip '+clip)
    a=np.fromfile(path,'<f4').reshape(-1,156,7)
    assert np.isfinite(a).all() and abs(np.linalg.norm(a[:,:,:4],axis=-1)-1).max()<.001
    return path,a
def matrices(anim):
    r=Rotation.from_quat(anim[:,:,:4].reshape(-1,4)).as_matrix().reshape(len(anim),156,3,3)
    t=anim[:,:,4:]-np.einsum('nbij,bj->nbi',r,pivot)
    m=np.concatenate([r,t[...,None]],3).astype('f4').astype('d')
    m[:,:,:,3]*=1000
    return m
def read_surface(path,k):
    d=dict(np.load(path))
    p=np.ascontiguousarray(d['pos'],'d')*1000.
    t=np.ascontiguousarray(d['faces'],'i')
    z=np.array(d.get('region',np.zeros(len(p))),'i')
    if k=='shorts':z=np.full(len(p),16,'i')
    w=np.ascontiguousarray(d['weights'],'d')
    i=np.ascontiguousarray(d['ids'],'i')
    assert i.shape==w.shape==(len(p),4) and z.shape==(len(p),)
    assert i.min()>=0 and i.max()<156 and np.isfinite(p).all() and np.isfinite(w).all()
    assert 1<=z.min() and z.max()<=16
    assert t.min()>=0 and t.max()<len(p) and t.shape[1]==3
    return p,i,w,t,z
def surfaces(root,only=False):
    meshes={};ranges={}
    start=0;tris=[]
    for k in ('body','shorts'):
        path=root/(k+'.npz')
        if k=='shorts' and (only or not path.exists()):break
        p,i,w,t,z=meshes[k]=read_surface(path,k)
        ranges[k]=slice(start,start+len(p))
        tris.append(t+start)
        start+=len(p)
    p,i,w,z=(np.ascontiguousarray(np.concatenate([s[j]for s in meshes.values()]))for j in (0,1,2,4))
    return (p,i,w,np.concatenate(tris),z),meshes,ranges
def deltas(root,clip,ranges,n):
    file=root/'Delta'/(clip+'.npz')
    if not file.is_file():return {}
    data=dict(np.load(file))
    pack={}
    for k,o in ranges.items():
        if k not in data:continue
        x=data[k]
        idx=data.get(k+'_idx',np.arange(o.stop-o.start))
        assert x.shape==(n,len(idx),3) and np.isfinite(x).all(),(x.shape,n,len(idx))
        assert idx.ndim==1 and len(np.unique(idx))==len(idx)
        if len(idx):assert idx.min()>=0 and idx.max()<(o.stop-o.start)
        pack[k]=(idx+o.start,x)
    return pack
def shape(v,d,f):
    if d:
        for i,x in d.values():v[i]+=x[f].astype('d')*1000.
    return v
def topo(q):
    p,i,w,t,z=q
    a,b,c=p[t].transpose(1,0,2)
    x=np.cross(b-a,c-a)
    ar=np.linalg.norm(x,axis=1)*.5
    e=np.column_stack([t.ravel(),np.roll(t,1,axis=1).ravel()])
    e0=e.copy()
    def stats(edges,n):
        de,inv,cnt=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True)
        signs=np.bincount(inv.ravel(),np.sign(edges[:,0]-edges[:,1]))
        bd=de[cnt==1]
        loops=0
        if len(bd):
            nodes,y=np.unique(bd,return_inverse=True)
            h=coo_matrix((np.ones(len(bd)),y.reshape(-1,2).T),shape=(len(nodes),)*2)
            loops=connected_components(h,directed=False)[0]
        M=coo_matrix((np.ones(len(de)),de.T),shape=(n,n))
        return dict(vertices=n,edges=len(de),triangles=len(t),euler=n-len(de)+len(t),
                    components=connected_components(M,directed=False)[0],boundary=int((cnt==1).sum()),boundary_groups=loops,
                    nonmanifold=int((cnt>2).sum()),inconsistent=int(((cnt==2)&(signs!=0)).sum()))
    _,ind,inv=np.unique(np.round(p,4),axis=0,return_inverse=True,return_index=True)
    inv=inv.ravel()
    W=np.zeros((len(p),156))
    np.add.at(W,(np.arange(len(p))[:,None],i),w)
    dW=abs(W-W[ind][inv])
    return dict(raw=stats(e0,len(p)),welded=stats(inv[e0],len(ind)),coincident=len(p)-len(ind),
                minArea_mm2=float(ar.min()),tiny=int((ar<1e-6).sum()),area_m2=float(ar.sum()/1e6),signedVolume_L=float(np.sum(a*x)/6e6),
                maxWeightError=float(abs(w.sum(1)-1).max()),minWeight=float(w.min()),usedBones=int((W.sum(0)>0).sum()),
                maxCoincidentWeightDisagreement=float(dW.max()),maxWeightJumpPerEdge=float(abs(W[e[:,1]]-W[e[:,0]]).max()),
                regions=np.bincount(z).tolist())
def tag_faces(t,z):
    a,b,c=z[t].T
    return np.where(b==c,b,a).astype('i')
def prepare(q):
    p,ids,w,t,z=q
    rows,n,roots=build_forest(p,t,np.zeros(len(t),'i'))
    tr=t[rows]
    _,inv=np.unique(p.round(4),axis=0,return_inverse=True)
    return tr,inv.ravel()[tr],n,tag_faces(tr,z)
@njit(cache=True,nogil=True)
def intersect(v,t,shared,n,z):
    bounds=refit(v,t,n)
    stack=np.zeros((192,2),np.int32)
    stat=np.zeros((17,17,6))
    top=1
    while top:
        top-=1
        x,y=stack[top,0],stack[top,1]
        if x>y:continue
        if bounds[x,0]>bounds[y,3] or bounds[x,3]<bounds[y,0] or bounds[x,1]>bounds[y,4] or bounds[x,4]<bounds[y,1] or bounds[x,2]>bounds[y,5] or bounds[x,5]<bounds[y,2]:continue
        if x==y and n[x,2]==0:
            a,b=x+1,n[x,1]
            stack[top,0],stack[top,1]=a,a
            stack[top+1,0],stack[top+1,1]=a,b
            stack[top+2,0],stack[top+2,1]=b,b
            top+=3
            continue
        if n[x,2]==0 or n[y,2]==0:
            if n[x,2]==0 and (n[y,2]>0 or n[x,0]-x>=n[y,0]-y):
                stack[top,0],stack[top,1]=x+1,y
                stack[top+1,0],stack[top+1,1]=n[x,1],y
            else:
                stack[top,0],stack[top,1]=x,y+1
                stack[top+1,0],stack[top+1,1]=x,n[y,1]
            top+=2
            continue
        for i in range(n[x,1],n[x,1]+n[x,2]):
            for j in range(max(i+1,n[y,1]),n[y,1]+n[y,2]):
                skip=False
                for a in range(3):
                    k=shared[i,a]
                    if k==shared[j,0] or k==shared[j,1] or k==shared[j,2]:skip=True;break
                if skip:continue
                p,l,L,h=crossing(v,t,i,j)
                if L<=0.:continue
                r=stat[min(z[i],z[j]),max(z[i],z[j])]
                r[0]+=1
                r[1]+=L
                r[2]=max(r[2],h)
                for d in range(3):r[d+3]+=L*(p[d]+.5*L*l[d])
    return stat
def summaries(data,frames):
    p={}
    for i,j in zip(*np.where(data[:,:,:,0].sum(0)>0)):
        r=data[:,i,j];k=int(np.argmax(r[:,1]))
        p[reg[i]+'-'+reg[j]]=dict(frames=int((r[:,0]>0).sum()),peak_pairs=int(r[:,0].max()),max_mm=round(float(r[k,1]),3),
            total_mm=round(float(r[:,1].sum()),2),at=int(frames[k]),span_mm=round(float(r[:,2].max()),3),center_world_mm=(r[k,3:]/r[k,1]).round(1).tolist())
    return dict(sorted(p.items(),key=lambda x:-x[1]['total_mm']))
def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('clips',nargs='+')
    parser.add_argument('--root',type=Path,default=Q/'Anatomy')
    parser.add_argument('--out',type=Path,default=P/'Debug')
    parser.add_argument('--body-only',action='store_true')
    parser.add_argument('--lbs',action='store_true')
    parser.add_argument('--frames',nargs='+',type=int)
    parser.add_argument('--workers',type=int,default=6)
    args=parser.parse_args()
    start=time.perf_counter()
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    q,meshes,ranges=surfaces(args.root,args.body_only)
    tree=prepare(q)
    tops={k:topo(m)for k,m in meshes.items()}
    for k,t in tops.items():print(k,t['raw'],'degenerate',t['tiny'],'weightError',t['maxWeightError'])
    rest=summaries(intersect(q[0],*tree)[None,...],[0])
    print('bind',[(k,x['peak_pairs'])for k,x in rest.items()],flush=True)
    for clip in args.clips:
        path,a=read_anim(clip)
        m=matrices(a)
        d={}if args.lbs else deltas(args.root,clip,ranges,len(m))
        fr=np.array(args.frames or range(1,len(m)+1))
        assert fr.min()>=1 and fr.max()<=len(m)
        def one(f):
            j=f-1
            return intersect(shape(skin(q[0],q[1],q[2],m[j]),d,j),*tree)
        with ThreadPoolExecutor(args.workers)as pool:
            result=np.array([one(fr[0]),*pool.map(one,fr[1:])])
        stats=summaries(result,fr)
        for name,arr in [('body',result[:,1:16,1:16]),('body-shorts',result[:,1:16,16:]),('shorts',result[:,16:,16:])]:
            cnt=arr[:,:,:,0].sum((1,2));length=arr[:,:,:,1].sum((1,2))
            print(clip,name,int((cnt>0).sum()),'/',len(fr),'peak pairs',int(cnt.max()),'length peak',round(length.max(),2),'mm @',fr[length.argmax()])
        for k,v in list(stats.items())[:32]:
            print(k,v['frames'],'frames',v['max_mm'],'mm @',v['at'],'span',v['span_mm'],'center',v['center_world_mm'])
        base=clip+('-LBS' if args.lbs else '')
        (out/(base+'.json')).write_text(json.dumps(dict(clip=clip,frames=fr.tolist(),regions=reg,topology=tops,bind=rest,posed=stats,active_deltas=list(d),input=sha(path)),ensure_ascii=False,indent=1),'utf8')
        np.savez_compressed(out/(base+'.npz'),frames=fr,groups=result)
        print('elapsed',round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':run()

