# V48/QA/geometry.py triangle kernels retained in the independent V50 tool.
"""Independent triangle and views audit. Coordinates in mm, all angles in radians."""
import numpy as np
from numba import njit
from math import ceil,sqrt

@njit(inline='always')
def diff(x,y):
    return (x[0]-y[0],x[1]-y[1],x[2]-y[2])

@njit(inline='always')
def cross(x,y):
    return (x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0])

@njit(inline='always')
def dot(x,y):
    return x[0]*y[0]+x[1]*y[1]+x[2]*y[2]

@njit(inline='always')
def along(x,y,t):
    return x[0]+y[0]*t,x[1]+y[1]*t,x[2]+y[2]*t

@njit(cache=True,nogil=True)
def skin(p,ids,w,M):
    out=np.empty_like(p)
    for i in range(len(p)):
        for k in range(3):
            s=0.
            for j in range(4):
                if w[i,j]==0:continue
                r=M[ids[i,j],k]
                s+=w[i,j]*(r[0]*p[i,0]+r[1]*p[i,1]+r[2]*p[i,2]+r[3])
            out[i,k]=s
    return out

@njit(cache=True,nogil=True)
def refit(V,T,N):
    bounds=np.empty((len(N),6))
    for k in range(len(N)-1,-1,-1):
        h=N[k,2]
        if h>0:
            a=N[k,1]
            for i in range(3):
                lo=1e20
                hi=-1e20
                for j in range(a,a+h):
                    x,y,z=V[T[j,0],i],V[T[j,1],i],V[T[j,2],i]
                    lo=min(lo,x,y,z)
                    hi=max(hi,x,y,z)
                bounds[k,i],bounds[k,i+3]=lo,hi
        else:
            r=N[k,1]
            for i in range(3):
                bounds[k,i]=min(bounds[k+1,i],bounds[r,i])
                bounds[k,i+3]=max(bounds[k+1,i+3],bounds[r,i+3])
    return bounds

@njit(inline='always')
def clip(a,b,c,da,db,dc,line):
    # Endpoints of a triangle's cut by a plane represented in signed distances.
    if da*db<=0 and da*dc<=0 and (da!=0 or db*dc>0):
        m,n,p,r,s,t=a,b,c,da,db,dc
    elif db*da<=0 and db*dc<=0 and (db!=0 or da*dc>0):
        m,n,p,r,s,t=b,a,c,db,da,dc
    else:
        m,n,p,r,s,t=c,a,b,dc,da,db
    x=along(m,diff(n,m),r/(r-s) if r!=s else 0.)
    y=along(m,diff(p,m),r/(r-t) if r!=t else 0.)
    xx,yy=dot(x,line),dot(y,line)
    if yy<xx:return y,yy,xx
    return x,xx,yy

@njit(cache=True,nogil=True)
def crossing(V,T,ia,ib):
    no=(0.,0.,0.),(0.,0.,0.),0.,0.
    a,b,c=V[T[ia,0]],V[T[ia,1]],V[T[ia,2]]
    d,e,f=V[T[ib,0]],V[T[ib,1]],V[T[ib,2]]
    for i in range(3):
        if min(a[i],b[i],c[i])>max(d[i],e[i],f[i]) or max(a[i],b[i],c[i])<min(d[i],e[i],f[i]):return no
    A=cross(diff(b,a),diff(c,a))
    dd,de,df=dot(diff(d,a),A),dot(diff(e,a),A),dot(diff(f,a),A)
    if min(dd,de,df)>0 or max(dd,de,df)<0:return no
    D=cross(diff(e,d),diff(f,d))
    da,db,dc=dot(diff(a,d),D),dot(diff(b,d),D),dot(diff(c,d),D)
    if min(da,db,dc)>0 or max(da,db,dc)<0:return no
    line=cross(A,D)
    l=sqrt(dot(line,line))
    if l<1e-12:return no
    line=line[0]/l,line[1]/l,line[2]/l
    p,lo,hi=clip(a,b,c,da,db,dc,line)
    q,low,high=clip(d,e,f,dd,de,df,line)
    length=min(hi,high)-max(lo,low)
    if length<=.001:return no
    dep=max(min(-min(da,db,dc),max(da,db,dc))/sqrt(dot(D,D)),min(-min(dd,de,df),max(dd,de,df))/sqrt(dot(A,A)))
    return along(p,line,max(0.,low-lo)),line,length,dep

def build_forest(points,triangle,labels):
    """One disjoint root per object/group. Dynamic AABBs, rest-space splits."""
    C=points[triangle].mean(1)
    nodes,rows,roots=[],[],{}
    def descend(ids):
        k=len(nodes)
        nodes.append(None)
        if len(ids)<=4:
            nodes[k]=[k+1,len(rows),len(ids)]
            rows.extend(ids)
        else:
            c=C[ids]
            axis=np.ptp(c,axis=0).argmax()
            m=len(ids)//2
            p=np.argpartition(c[:,axis],m)
            descend(ids[p[:m]])
            r=descend(ids[p[m:]])
            nodes[k]=[len(nodes),r,0]
        return k
    for lbl in np.unique(labels):
        if lbl<0:continue
        roots[lbl]=descend(np.flatnonzero(labels==lbl))
    return np.asarray(rows,np.int32),np.asarray(nodes,np.int32),roots

