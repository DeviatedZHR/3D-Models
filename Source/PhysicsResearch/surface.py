"""Exact closest triangle + parity queries. Length units: mm. V48 QA read-only."""
import os,sys
from pathlib import Path
P=Path(__file__).resolve().parent
os.environ['NUMBA_CACHE_DIR']=str(P/'cache_jit')
sys.path.insert(0,str(P.parent/'V48'/'QA'))
import numpy as np
from numba import njit
from math import sqrt
from geometry import build_forest,refit,ray_hits,diff,dot,cross,along
from functools import lru_cache
import reader

@njit(inline='always')
def foot(a,d,v):
    return along(a,d,min(1.,max(0.,dot(d,v)/max(1e-20,dot(d,d)))))
@njit
def near_tri(a,b,c,p):
    ab,ac,bc=diff(b,a),diff(c,a),diff(c,b)
    ap,bp,cp=diff(p,a),diff(p,b),diff(p,c)
    n=cross(ab,ac)
    if dot(n,n)>1e-18 and dot(cross(ab,ap),n)>=0 and dot(cross(bc,bp),n)>=0 and dot(cross(ac,cp),n)<=0:
        hit=along(p,n,-dot(ap,n)/dot(n,n))
    else:
        hit=foot(a,ab,ap);h1=foot(a,ac,ap);h2=foot(b,bc,bp)
        d=diff(p,hit);d1=diff(p,h1);d2=diff(p,h2)
        if dot(d1,d1)<dot(d,d):hit=h1;d=d1
        if dot(d2,d2)<dot(d,d):hit=h2
    d=diff(p,hit)
    return dot(d,d),d,n

@njit(inline='always')
def box(p,b):
    q=0.
    for k in range(3):q+=max(0.,b[k]-p[k],p[k]-b[k+3])**2
    return q
@njit
def query(X,V,T,N,B,cut,parity):
    # Negative distance by parity for closed body. On open sheets use a local
    # oriented face for the solver only; never report these as solid depths.
    out=np.zeros((len(X),5))
    stack=np.empty(100,np.int32)
    for i in range(len(X)):
        p=X[i]
        best=cut*cut;stack[0]=0;top=1;idx=-1
        dv=(0.,0.,0.);nn=(0.,0.,0.)
        while top:
            top-=1;j=stack[top]
            if box(p,B[j])>best:continue
            if N[j,2]==0:
                a=j+1;b=N[j,1]
                if box(p,B[a])<box(p,B[b]):a,b=b,a
                stack[top]=a;stack[top+1]=b;top+=2
            else:
                for f in range(N[j,1],N[j,1]+N[j,2]):
                    val,r,n=near_tri(V[T[f,0]],V[T[f,1]],V[T[f,2]],p)
                    if val<best:
                        dv=r;nn=n;best=val;idx=f
        out[i,4]=idx
        if idx==-1:out[i,0]=cut;continue
        sign=1.
        if parity:
            if ray_hits(V,T,N,B,0,p,(.37214731,.6135907,.9799271),False)%2:sign=-1.
        elif dot(dv,nn)<0:sign=-1.
        d=sqrt(best)
        out[i,0]=sign*d
        for k in range(3):
            out[i,1+k]=dv[k]*sign/d if d>1e-9 else nn[k]/max(sqrt(dot(nn,nn)),1.e-15)
    return out

@lru_cache(None)
def template(keys):
    v=[];t=[];ofs=0
    for k in keys:
        v.append(reader.rest(k)*1000)
        t.append(reader.faces(k).astype('i')+ofs);ofs+=len(v[-1])
    f=np.vstack(t);r,n,_=build_forest(np.vstack(v),f,np.zeros(len(f),'i'))
    return f[r],n
def scene(keys,x):
    t,n=template(tuple(keys))
    v=np.ascontiguousarray(np.vstack([x[k] for k in keys]),dtype='d')
    return v,t,n,refit(v,t,n)
def closed():
    f=reader.faces(0)
    a=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    _,cnt=np.unique(np.sort(a,axis=1),return_counts=True,axis=0)
    b=reader.rest(0)[f]*1000
    return dict(faces=len(f),boundary_or_nonmanifold=int((cnt!=2).sum()),oriented=bool(len(np.unique(a,axis=0))==len(a)),rest_volume_L=float((np.cross(b[:,1],b[:,2])*b[:,0]).sum()/6e6))

