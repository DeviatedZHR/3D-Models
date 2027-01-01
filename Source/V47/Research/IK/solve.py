"""Optional offline contact IK. Never writes to the project's motion or skin tracks."""
from pathlib import Path
import sys, os, json, csv, time
P=Path(__file__).resolve().parent
Q=P.parents[1]
sys.dont_write_bytecode=True
os.environ['NUMBA_CACHE_DIR']=str(P.parent/'Scratch'/'IKcache')
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path[:0]=[str(Q/'Validation'),str(Q/'Anatomy')]
import motion, scan, layers, drive
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from concurrent.futures import ThreadPoolExecutor
from numba import njit
from geometry import skin,refit,ray_hits,nearest,evaluate
from numpy.linalg import norm

@njit(nogil=True,cache=True)
def pressures(V,T,N,B,I,axes):
    # Six directions to reduce reliance on the open garment-side cut of the region mask.
    out=np.zeros((len(I),4))
    for row in range(len(I)):
        x=V[I[row]]
        if x[0]<B[0,0] or x[1]<B[0,1] or x[2]<B[0,2] or x[0]>B[0,3] or x[1]>B[0,4] or x[2]>B[0,5]:continue
        p=x[0],x[1],x[2]
        votes=0
        for j in range(6):
            votes+=ray_hits(V,T,N,B,0,p,axes[j],False)%2
            if j+1-votes>=3:break
            if votes>=4:
                out[row,0]=nearest(V,T,N,B,0,p)
                # Opposite gradient of the nearest-surface unsigned distance, interior.
                for k in range(3):
                    l=x-.35*axes[k]
                    r=x+.35*axes[k]
                    out[row,k+1]=(nearest(V,T,N,B,0,(l[0],l[1],l[2]))-nearest(V,T,N,B,0,(r[0],r[1],r[2])))/.7
                break
    return out

def unit(v):return v/max(1e-12,norm(v))
def target(frame,side,V,T,N,B,I,axes):
    data=pressures(V,T,N,B,I,axes)
    dep=data[:,0]
    peak=dep.max()
    if peak<.05:return np.zeros(3)
    # Wrist–middle knuckle gives the palm axis. In a deep overlap, use the palm's
    # radial position w.r.t. the thigh to resolve inconsistent fingertip gradients.
    W,M=frame[np.array([41,45])+27*side,4:].astype(float)*1000
    C=W+.58*(M-W)
    H,K=frame[np.array([101,103])+8*side,4:].astype(float)*1000
    tangent=unit(K-H)
    radial=unit(C-H-tangent*np.clip((C-H)@tangent,0,norm(H-K)))
    prior=np.clip((peak-3.)/28.,0.,1.)*.55
    direction=unit(unit((dep**2)@data[:,1:])+prior*radial)
    return direction*min(24.,peak*1.08+1.6)
def align(a,b):
    x=unit(a);y=unit(b)
    v=np.cross(x,y)
    return Rotation.from_rotvec(unit(v)*np.arctan2(norm(v),x@y))
def reach(A,B,C,delta):
    # Following the shortest swing of the whole arm preserves its bend plane.
    a,b=norm(B-A),norm(C-B)
    r0=unit(C-A)
    v0=unit((B-A)-r0*((B-A)@r0))
    if norm(v0)<.5:return B,C
    for step in range(17):
        goal=C+delta*.79**step
        r=unit(goal-A)
        d=np.clip(norm(goal-A),abs(a-b)+1.e-7,a+b-1.e-7)
        W=A+r*d
        x=(a*a-b*b+d*d)/(2*d)
        E=A+r*x+align(r0,r).apply(v0)*np.sqrt(max(0,a*a-x*x))
        if norm(E-B)<=26. and norm(W-C)<=24.0001 and align(B-A,E-A).magnitude()<.14 and align(C-B,W-E).magnitude()<.14:
            return E,W
    return B,C
def apply_ik(raw,targ):
    out=raw.copy()
    d=Rotation.from_quat(raw[:,1,:4]).as_matrix()
    local=np.einsum('tba,tsb->tsa',d,targ)
    filtered=np.einsum('tab,tsb->tsa',d,gaussian_filter1d(local,1.45,axis=0,mode='nearest'))
    for old,new,targets in zip(raw,out,filtered):
        for s,v in enumerate(targets):
            if norm(v)<.001:continue
            k=s*27
            A,B,C=old[k+np.array([37,39,41]),4:].astype(float)*1000
            E,W=reach(A,B,C,v)
            def transform(ids,src,dst,rot):
                j=k+np.array(ids)
                new[j,:4]=(rot*Rotation.from_quat(old[j,:4])).as_quat()
                new[j,4:]=(rot.apply(old[j,4:].astype(float)*1000-src)+dst)*.001
            transform([37,38,62],A,A,align(B-A,E-A))
            transform([39,40,57,58,59,60,61],B,E,align(C-B,W-E))
            new[k+41:k+57,4:]=old[k+41:k+57,4:].astype(float)+(W-C)*.001
    return out

def recompute(raw):
    data={}
    parts=[drive.features(raw[j:j+20]) for j in range(0,len(raw),20)]
    for key,block in zip(('body','shorts'),zip(*parts)):
        v=np.rint(np.concatenate(block)*100).astype('f')*np.float32(.00001)
        idx=np.flatnonzero(np.any(v!=0,axis=(0,2)))
        data[key]=v[:,idx]
        data[key+'_idx']=drive.ix[idx] if key=='body' else idx
    return data
def main():
    start=time.perf_counter()
    def log(*v):print(round(time.perf_counter()-start,1),*v,flush=True)
    name='seat'
    z=motion.model.load()
    anim,_,tracks,source,_=motion.get_motion(z,motion.clips()[name])
    n=len(anim);assert n==125
    anatomy=Q/'Anatomy'
    q,meshes,ranges=scan.surfaces(anatomy)
    D=scan.deltas(anatomy,name,ranges,n)
    assert set(D)==set(ranges)
    for r in ('body.npz','shorts.npz','Delta/'+name+'.npz','drive.py'):
        source[r]=scan.sha(anatomy/r)
    cfg=list(layers.build(z,q)[0])
    groups=['hand_leg','hand_shorts','hand_main','cuff_main','sleeve_main','body_sleeves']
    sel=[layers.grp.index(tag)for tag in groups]
    cfg[2]=cfg[2][np.isin(cfg[2][:,2],sel)]
    labels=layers.make_tags(z,q)
    T=q[3][labels==849]
    rows,N,roots=scan.build_forest(q[0],T,np.zeros(len(T),'i'));T=T[rows]
    hands=[np.unique(q[3][labels==val])[::4].copy()for val in [848,844]]
    base=scan.matrices(anim)
    def frame(m,i,d):return scan.shape(skin(q[0],q[1],q[2],m[i]),d,i)
    def compute(i):
        V=frame(base,i,D);B=refit(V,T,N)
        return [target(anim[i],s,V,T,N,B,h,cfg[5])for s,h in enumerate(hands)]
    def batch(f,items):
        first=f(items[0])
        with ThreadPoolExecutor(max_workers=4)as pool:
            return [first,*pool.map(f,items[1:])]
    log('loaded',len(T),list(map(len,hands)))
    targets=np.array(batch(compute,list(range(n))))
    log('target frames',np.sum(norm(targets,axis=2)>0,axis=0))
    mod=apply_ik(anim,targets)
    alt=scan.matrices(mod)
    (P/'seat-ik-test.bin').write_bytes(mod.tobytes())
    active=recompute(mod)
    np.savez_compressed(P/'seat-ik-body.npz',**active)
    src={'motion':scan.sha(P/'seat-ik-test.bin'),'skin':scan.sha(P/'seat-ik-body.npz')}
    D1={k:(active[k+'_idx']+o.start,active[k])for k,o in ranges.items()}
    log('solved',mod.shape)
    def audit(k):
        t,i=divmod(k,n)
        m,d=(base,D)if t==0 else (alt,D1)
        b=frame(m,i,d)
        v=skin(z['p'],z['ids'],z['w'],m[i])
        motion.model.apply(v,tracks.get(i,[]))
        geo,vis=evaluate(np.vstack((v,b)),*cfg)
        return np.column_stack((geo[sel,:4],vis[sel,:,0].max(1)))
    vals=np.asarray(batch(audit,list(range(n*2)))).reshape(2,n,len(sel),5)
    np.savez_compressed(P/'audit.npz',raw=anim,mod=mod,target=targets,values=vals,groups=groups)
    info={'source':source,'test':src,'sample_vertices_per_side':list(map(len,hands)),'leg_faces':len(T),'fps':24,'frames':n}
    (P/'source.json').write_text(json.dumps(info,indent=2),'utf8')
    log('measured')
    for g,k in enumerate(groups):
        print(k,[(int((x[:,0]>0).sum()),int(x[:,0].sum()),round(x[:,3].max(),2),int((x[:,4]>=12).sum()),round(x[:,4].max(),2))for x in vals[:,:,g,:]])
if __name__=='__main__':main()

