"""KFW1. Bake local coordinates and relative draw offsets, never touch rig/mesh sources."""
from load import P,UV,B,A,D,slots,edges,rows
from scipy.spatial import cKDTree
import numpy as np,struct,json

def shell(F,vein):
    # Open twisted ribbon. Trace both physical edges between opposite poles.
    E,N=np.unique(np.sort(edges(F),axis=1),axis=0,return_counts=True)
    assert N.max()==2
    boundary=E[N==1]; ring,H=np.unique(boundary,return_counts=True)
    assert np.all(H==2)
    Q=P[ring]
    p,q=np.unravel_index(np.argmax(np.linalg.norm(Q[:,None]-Q[None,:],axis=-1)),(len(Q),)*2)
    if Q[p,2]<Q[q,2]:p,q=q,p
    root,tip=ring[[p,q]]
    adjacent={i:[] for i in ring}
    for i,j in boundary:adjacent[i].append(j);adjacent[j].append(i)
    paths=[]
    for start in adjacent[root]:
        chain=[root,start]
        while chain[-1]!=tip:
            a,b=adjacent[chain[-1]]
            chain.append(a if a!=chain[-2] else b)
            assert len(chain)<len(ring)+1
        paths.append(np.array(chain))
    assert sum(map(len,paths))==len(ring)+2
    ref=cKDTree(P[np.unique(vein)])
    paths.sort(key=lambda chain:np.mean(ref.query(P[chain])[0]))
    first=F.min();n=F.max()+1-first;uv=np.zeros((n,2))
    # Convex lenticular boundary; uniform arc-length on each side.
    for side,chain in enumerate(paths):
        t=np.r_[0.,np.linalg.norm(np.diff(P[chain],axis=0),axis=1).cumsum()]
        t/=t[-1];uv[chain-first,0]=t
        uv[chain-first,1]=.5+(side-.5)*np.cbrt(4.*t*(1.-t))
    # Positive mean value coordinates across the original nonuniform triangulation.
    W=np.zeros((n,n))
    for m in range(3):
        i,j,k=np.roll(F,m,axis=1).T
        u=P[j]-P[i];v=P[k]-P[i]
        lu=np.linalg.norm(u,axis=1);lv=np.linalg.norm(v,axis=1)
        tan=np.linalg.norm(np.cross(u,v),axis=1)/np.maximum(1e-20,lu*lv+np.sum(u*v,axis=1))
        np.add.at(W,(i-first,j-first),tan/lu);np.add.at(W,(i-first,k-first),tan/lv)
    J=ring-first;I=np.setdiff1d(np.arange(n),J)
    W=np.diag(W.sum(1))-W
    uv[I]=np.linalg.solve(W[np.ix_(I,I)],-W[np.ix_(I,J)]@uv[J])
    return uv,paths

def trim(I,paths):
    """Arc projection onto closest rail, including shorter terminal threads. Tube cross-coordinate follows source UV."""
    X=P[I]
    a,b=np.concatenate([p[:-1] for p in paths]),np.concatenate([p[1:] for p in paths])
    ab=P[b]-P[a]; ds=np.linalg.norm(ab,axis=1)
    st=np.concatenate([np.r_[0.,seg.cumsum()[:-1]]/seg.sum() for seg in np.split(ds,[len(paths[0])-1])])
    dt=np.concatenate([seg/seg.sum() for seg in np.split(ds,[len(paths[0])-1])])
    delta=X[:,None]-P[a][None]
    frac=(np.sum(delta*ab[None],axis=2)/ds**2).clip(0,1)
    sel=np.argmin(np.linalg.norm(delta-frac[:,:,None]*ab[None],axis=2),axis=1)
    u=(st+frac*dt)[np.arange(len(I)),sel]
    return np.c_[u,np.clip(UV[I,0],0.,1.)]

components={k:sorted(rows(F,k!=30),key=lambda x:x.min()) for k,(_,F) in slots.items()}
assert [len(components[k]) for k in (30,38,32)]==[10,10,30]
out=bytearray(struct.pack('<4sI',b'KFW1',len(P)));data=bytearray()
offset={k:0 for k in slots};layers=[30,38,32,32,32]
allv=set();report=[]
for bundle in range(10):
    group=[components[30][bundle],components[38][bundle]]+components[32][bundle*3:bundle*3+3]
    suv,paths=shell(*group[:2])
    desc=[]
    for level,(k,F) in enumerate(zip(layers,group)):
        I=np.unique(F)
        assert I.size==I[-1]+1-I[0] and not allv.intersection(I)
        allv.update(I);assert np.array_equal(slots[k][1][offset[k]:offset[k]+len(F)],F)
        st=suv if level==0 else trim(I,paths)
        assert np.isfinite(st).all() and st.min()>=-1e-7 and st.max()<=1.0000001
        q=np.rint(st*65535.).astype('<u2')
        if not level:
            u,v,w=q[F-I[0]].astype(np.int64).transpose(1,0,2)
            z=(v[:,0]-u[:,0])*(w[:,1]-u[:,1])-(v[:,1]-u[:,1])*(w[:,0]-u[:,0])
            print(bundle,'minUVArea',min(abs(z)), 'reversed',min(np.sum(z>0),np.sum(z<0)), 'degenerate',np.sum(z==0))
            assert np.all(z>0) or np.all(z<0)
        out+=struct.pack('<IHHHH',I[0],len(I),offset[k],len(F),k)
        data+=q.tobytes()
        desc.append(dict(slot=k,firstVertex=int(I[0]),vertices=int(I.size),firstTriangle=offset[k],triangles=len(F),bones=np.unique(B[I,0]).tolist()))
        offset[k]+=len(F)
    report.append(desc)
for k in offset:assert offset[k]==len(slots[k][1])
(A/'wings.bin').write_bytes(out+data)
(D/'mesh.json').write_text(json.dumps(report,indent=2))
print(len(out+data),'bytes',len(allv),'vertices',sum(offset.values()),'triangles')
