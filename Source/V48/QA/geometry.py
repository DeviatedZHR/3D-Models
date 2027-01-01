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

@njit(cache=True,nogil=True)
def ray_hits(V,T,N,bb,root,o,d,any_hit):
    # Stackless, preorder forest traversal. All surfaces count as two-sided.
    k=root
    end=N[root,0] if root>=0 else len(N)
    if k<0:k=0
    hits=0
    dx,dy,dz=1/d[0],1/d[1],1/d[2]
    while k<end:
        x0,x1=(bb[k,0]-o[0])*dx,(bb[k,3]-o[0])*dx
        y0,y1=(bb[k,1]-o[1])*dy,(bb[k,4]-o[1])*dy
        z0,z1=(bb[k,2]-o[2])*dz,(bb[k,5]-o[2])*dz
        if max(.1 if any_hit else 1.e-7,min(x0,x1),min(y0,y1),min(z0,z1))>min(max(x0,x1),max(y0,y1),max(z0,z1)):
            k=N[k,0]
            continue
        for j in range(N[k,1],N[k,1]+N[k,2]):
            a=V[T[j,0]]
            edge1,edge2=diff(V[T[j,1]],a),diff(V[T[j,2]],a)
            h=cross(d,edge2)
            det=dot(edge1,h)
            if abs(det)<1e-12:continue
            s=diff(o,a)
            u=dot(s,h)/det
            if u<0 or u>1:continue
            q=cross(s,edge1)
            v=dot(d,q)/det
            if v<0 or u+v>1:continue
            distance=dot(edge2,q)/det
            if any_hit:
                if distance>.1:return 1
            elif distance>1.e-7:
                hits+=1
        k+=1
    return hits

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

@njit(inline='always')
def edge_d2(p,v):
    vv=dot(v,v)
    t=min(1.,max(0.,dot(p,v)/vv)) if vv>0 else 0.
    r=along(p,v,-t)
    return dot(r,r)

@njit(cache=True,nogil=True)
def nearest(V,T,N,B,root,p):
    k=root
    end=N[k,0]
    best=1.e30
    while k<end:
        q=0.
        for i in range(3):
            b=max(0.,B[k,i]-p[i],p[i]-B[k,i+3])
            q+=b*b
        if q>best:
            k=N[k,0]
            continue
        for j in range(N[k,1],N[k,1]+N[k,2]):
            a,b,c=V[T[j,0]],V[T[j,1]],V[T[j,2]]
            ab,ac,bc=diff(b,a),diff(c,a),diff(c,b)
            ap,bp,cp=diff(p,a),diff(p,b),diff(p,c)
            n=cross(ab,ac)
            if dot(n,n)>1e-20 and dot(cross(ab,ap),n)>=0 and dot(cross(bc,bp),n)>=0 and dot(cross(ac,cp),n)<=0:
                d=dot(ap,n)
                best=min(best,d*d/dot(n,n))
            else:
                best=min(best,edge_d2(ap,ab),edge_d2(ap,ac),edge_d2(bp,bc))
        k+=1
    return sqrt(best)

@njit(cache=True,nogil=True)
def solid(V,T,N,B,root,cloth,axes):
    # Maximum orthogonal distance of an inside vertex to the nearest skin triangle.
    peak=0.
    for i in cloth:
        q=V[i]
        if q[0]<B[root,0] or q[1]<B[root,1] or q[2]<B[root,2] or q[0]>B[root,3] or q[1]>B[root,4] or q[2]>B[root,5]:continue
        p=q[0],q[1],q[2]
        votes=0
        for h in range(6):
            votes+=ray_hits(V,T,N,B,root,p,axes[h],False)%2
            if h+1-votes>=3:break
            if votes>=4:
                peak=max(peak,nearest(V,T,N,B,root,p))
                break
    return peak

@njit(cache=True,nogil=True)
def evaluate(V,T,N,pairs,allow,eyes,axes,indices,ngroups):
    B=refit(V,T,N)
    counts=np.zeros((ngroups,5))
    lengths=np.zeros((ngroups,len(eyes),4))
    stack=np.empty((128,2),np.int32)
    for pair in range(len(pairs)):
        root,other,g,use_hand,check_solid,lo,high=pairs[pair]
        stack[0,0]=root
        stack[0,1]=other
        top=1
        total=0
        while top:
            top-=1
            x,y=stack[top,0],stack[top,1]
            if B[x,0]>B[y,3] or B[x,3]<B[y,0] or B[x,1]>B[y,4] or B[x,4]<B[y,1] or B[x,2]>B[y,5] or B[x,5]<B[y,2]:continue
            if N[x,2]==0 or N[y,2]==0:
                if N[x,2]==0 and (N[y,2]>0 or N[x,0]-x>=N[y,0]-y):
                    stack[top,0],stack[top,1]=x+1,y
                    stack[top+1,0],stack[top+1,1]=N[x,1],y
                else:
                    stack[top,0],stack[top,1]=x,y+1
                    stack[top+1,0],stack[top+1,1]=x,N[y,1]
                top+=2
                continue
            for first in range(N[x,1],N[x,1]+N[x,2]):
                if use_hand and not allow[first]:continue
                for second in range(N[y,1],N[y,1]+N[y,2]):
                    p,line,l,dep=crossing(V,T,first,second)
                    if l==0:continue
                    total+=1
                    counts[g,1]+=l
                    counts[g,2]=max(counts[g,2],dep)
                    steps=ceil(l/5.)
                    for s in range(steps):
                        q=along(p,line,(s+.5)*l/steps)
                        for j in range(len(eyes)):
                            if ray_hits(V,T,N,B,-1,q,eyes[j],True):continue
                            proj=dot(line,eyes[j])
                            a=l/steps*sqrt(max(0.,1.-proj*proj))
                            lengths[g,j,0]+=a
                            for c in range(3):lengths[g,j,c+1]+=a*q[c]
            # End of a leaf pair.
        counts[g,0]+=total
        if total and check_solid:
            counts[g,3]=max(counts[g,3],solid(V,T,N,B,root,indices[lo:high],axes))
        if total:counts[g,4]+=1
    return counts,lengths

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

@njit(cache=True,nogil=True)
def cloth(V,T,M,ids,w,n0,adj):
    C=np.zeros((len(T),3))
    thin=flat=back=hinge=reverse=0
    for k in range(len(T)):
        a,b,c=V[T[k,0]],V[T[k,1]],V[T[k,2]]
        n=cross(diff(b,a),diff(c,a))
        mag=sqrt(dot(n,n))
        ratio=mag/n0[k,3]
        thin+=int(ratio<.1)
        flat+=int(ratio<.01)
        orient=0.
        for j in range(3):
            i=T[k,j]
            for h in range(4):
                if w[i,h]==0:continue
                m=M[ids[i,h]]
                for c1 in range(3):
                    orient+=n[c1]*dot(m[c1],n0[k])*w[i,h]
        back+=int(orient<0)
        for j in range(3):C[k,j]=n[j]/max(mag,1e-18)
    for x,y in adj:
        d=dot(C[x],C[y])
        hinge+=int(d<0)
        reverse+=int(d<-.8660254037844386)
    return thin,flat,back,hinge,reverse


