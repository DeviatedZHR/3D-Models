"""Local seam and XPBD experiments; solver has no frame or motion ID.
Coordinates in mm, unit free mass. E2 is a pose-driven discrete projection,
not a full inertial cloth time-integrator.
"""
import numpy as np
from surface import query, njit, reader
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import dijkstra,connected_components
from functools import lru_cache
from math import atan2,sqrt,sin,cos
from geometry import diff,cross,dot
norm=lambda x:np.linalg.norm(x,axis=-1)
def ease(x,a,b):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def length(x,e):return norm(x[e[:,0]]-x[e[:,1]])
def signed(x,h):
    a,b,c,d=x[h].transpose(1,0,2)
    e=b-a;e/=np.maximum(norm(e)[:,None],1e-10)
    m,n=np.cross(e,c-a),np.cross(d-a,e)
    return np.arctan2((np.cross(m,n)*e).sum(1),(m*n).sum(1))

@lru_cache(None)
def mapping(k,j):
    a,b=reader.seam(k,j)
    ix=dict(zip(a,b))
    allowed={tuple(sorted(e)) for e in reader.boundary_edges(j)}
    edges=np.array([e for e in reader.boundary_edges(k) if all(v in ix for v in e) and tuple(sorted(ix[v] for v in e)) in allowed])
    points=[];weights=[]
    for u,v in edges:
        count=max(1,int(np.ceil(norm(reader.rest(k)[u]-reader.rest(k)[v])*500)))
        for t in np.arange(1,count)/count:
            points.append((int(u),int(v),int(ix[u]),int(ix[v])))
            weights.append(t)
    return a,b,edges,np.array(points,int).reshape(-1,4),np.array(weights)
def gap(k,j,x,y):
    a,b,ed,pts,w=mapping(k,j)
    d=x[a]-y[b];i=int(np.argmax(norm(d)))
    u,v,r,s=pts.T
    mid=(1-w[:,None])*(x[u]-y[r])+w[:,None]*(x[v]-y[s])
    ds=norm(np.vstack([d,mid]))
    return ds,int(a[i]),int(b[i])

class Mesh:
    def __init__(self,k):
        self.k=k
        p=reader.rest(k)*1000
        _,self.ix,self.inv=np.unique(p.round(3),axis=0,return_index=True,return_inverse=True)
        self.inv=self.inv.ravel()
        self.p=p[self.ix];self.t=t=self.inv[reader.faces(k)]
        n=len(self.p)
        adj={}
        for a,b,c in t:
            for i,j,l in ((a,b,c),(b,c,a),(c,a,b)):
                adj.setdefault((min(i,j),max(i,j)),[]).append(l)
        self.e=e=np.array(list(adj),int);self.d=d=length(self.p,e)
        self.h=np.array([[a,b,*v] for (a,b),v in adj.items() if len(v)==2 and v[0]!=v[1]],int)
        self.phi=signed(self.p,self.h)
        a,b=reader.seam(k,943);self.pin=self.inv[a];self.dest=b
        graph=coo_matrix((d,e.T),shape=(n,n)).tocsr()
        g=dijkstra(graph,directed=False,indices=self.pin,min_only=True)
        self.g=g
        boundary=np.array([i for i,v in adj.items() if len(v)==1])
        cc=connected_components(coo_matrix((np.ones(len(boundary)),boundary.T),shape=(n,n)),directed=False)[1]
        self.exposed=np.setdiff1d(np.where(np.isin(cc,cc[self.pin]))[0],self.pin)
        # A harmonic extension of the measured seam displacement with an unmodified distal boundary.
        a=coo_matrix((1/np.maximum(d,1.),e.T),shape=(n,n)).tocsr()
        a=a+a.T;L=diags(a.sum(axis=1).A1)-a
        free=(g>0)&(g<195)
        W=np.zeros((n,len(self.pin)));W[self.pin]=np.eye(len(self.pin))
        W[free]=spsolve(L[free][:,free],-L[free][:,self.pin].toarray())
        self.W=W
        self.mob=1-ease(g,225,302)
        self.mob[self.pin]=0
        self.active=np.where(self.mob>0)[0]
        self.boundary=boundary
        order=np.argsort(-self.d)
        self.guard=self.e[order].copy(), self.d[order].copy()
        # displacement smoothing with implicit Dirichlet pins
        from scipy.sparse.linalg import factorized
        self.L=L.tocsr()
        self.factor=factorized((diags(np.ones(n))+16*L)[self.active][:,self.active].tocsc())
    def e1(self,x,dest):
        return x+self.W@(dest-x[self.pin])
    def metadata(self):
        return dict(nodes=len(self.ix),triangles=len(self.t),edges=len(self.e),hinges=len(self.h),
          pairs=len(self.pin),nonmatched=self.ix[self.exposed].tolist(),mobile=len(self.active),
          fixed_distal=int((self.g>=302).sum()),map_glb=list(zip(self.ix[self.pin].tolist(),self.dest.tolist())))

@njit
def xpbd(X,m,E,rest,H,phi,lam,bend,ref,guide_lam,contacts,start,iters,alpha_s,alpha_b):
    # XPBD accumulated multipliers. Positional seam equality by elimination (m=0).
    # Unilateral contact set is rebuilt each sweep. Re-linearized contacts reset multipliers.
    nc=len(contacts)
    lc=np.zeros((nc,len(X)))
    gn=np.empty((4,3))
    for it in range(iters):
        for i in range(len(X)):
            if m[i]==0:continue
            for z in range(3):
                val=-(X[i,z]-ref[i,z]+48.*guide_lam[i,z])/(48.+m[i])
                X[i,z]+=m[i]*val;guide_lam[i,z]+=val
        for l in range(len(E)):
            u=l if not it%2 else len(E)-1-l
            i,j=E[u];w=m[i]+m[j]
            if w<1.e-12:continue
            r=diff(X[i],X[j]);d=sqrt(dot(r,r)+1e-20)
            dl=-(d-rest[u]+alpha_s*lam[u])/(w+alpha_s)
            lam[u]+=dl
            for z in range(3):
                dx=r[z]*dl/d
                X[i,z]+=m[i]*dx;X[j,z]-=m[j]*dx
        # Signed dihedral at each true two-face edge, with the bind angle as rest.
        for l in range(len(H)):
            u=l if not it%2 else len(H)-1-l
            i,j,k,r=H[u]
            if m[i]+m[j]+m[k]+m[r]<1.e-12:continue
            e=diff(X[j],X[i]);p=diff(X[k],X[i]);q=diff(X[r],X[i])
            a=cross(e,p);b=cross(q,e)
            l2=dot(e,e);aa=dot(a,a);bb=dot(b,b)
            if min(aa,bb,l2)<1e-9:continue
            le=sqrt(l2)
            angle=atan2(dot(cross(a,b),e)/le,dot(a,b))-phi[u]
            angle=atan2(sin(angle),cos(angle))
            ta=dot(p,e)/l2;tb=dot(q,e)/l2
            w=alpha_b
            for z in range(3):
                gc=-le*a[z]/aa;gd=-le*b[z]/bb
                gj=-(ta*gc+tb*gd);gi=-(gc+gd+gj)
                gn[0,z]=gi;gn[1,z]=gj;gn[2,z]=gc;gn[3,z]=gd
                w+=m[i]*gi*gi+m[j]*gj*gj+m[k]*gc*gc+m[r]*gd*gd
            dl=-(angle+alpha_b*bend[u])/w
            if alpha_b>.01:
                # damp torque near flat/sliver hinges by limiting the dual increment
                cap=.14/w
                dl=max(-cap,min(cap,dl))
            bend[u]+=dl
            for s in range(4):
                v=H[u,s]
                for z in range(3):X[v,z]+=dl*m[v]*gn[s,z]
        for l in range(nc):
            for i in range(len(X)):
                if m[i]<1e-8:continue
                b=contacts[l,i,0]
                if b>5:continue
                for z in range(3):b+=(X[i,z]-start[i,z])*contacts[l,i,z+1]
                ac=.055 if l==0 else .12
                dl=max(-lc[l,i],-(b+ac*lc[l,i])/(m[i]+ac))
                lc[l,i]+=dl
                for z in range(3):X[i,z]+=m[i]*dl*contacts[l,i,z+1]

def pilot(M,goal,dest,body,coat,prev=None):
    # Previous material residual transports only the unfixed patch; no change to bones.
    y=goal.copy()
    if prev is not None:y+=.44*prev*M.mob[:,None]
    y[M.pin]=dest
    ref=y.copy()
    l=np.zeros(len(M.e));b=np.zeros(len(M.h));g=np.zeros_like(y)
    ids=M.active
    for step in range(5):
        con=np.full((2,len(y),4),1.e4)
        inner=query(y[ids],*body,65.,True)
        outer=query(y[ids],*coat,32.,False)
        # Inner wall: closest-body triangle outward. Outer obstacle is an open sheet.
        # Use outward oriented near faces only in the sleeve corridor; no solid-depth claim.
        inner[:,0]=np.maximum(inner[:,0]-1.35,-8.)
        outer[:,0]=np.maximum(outer[:,0]-1.45,-6.)
        outer[(M.g[ids]<9.) | (outer[:,4]<0) | (outer[:,0]>4.) | (outer[:,1]*(1 if M.k==938 else -1)<-.25),0]=1e4
        con[0,ids]=inner[:,:4];con[1,ids]=outer[:,:4]
        xpbd(y,M.mob,M.e,M.d,M.h,M.phi,l,b,ref,g,con,y.copy(),5,.022,.003)
    return y


@njit
def bounds(X,m,E,d,cycles):
    # Inextensible guard at the end of each batch; leave a strain band.
    for it in range(cycles):
        for j in range(len(E)):
            u=j
            i,k=E[u];w=m[i]+m[k]
            if w<1e-10:continue
            r=diff(X[i],X[k]);v=sqrt(dot(r,r)+1e-20)
            c=(min(1.22*d[u],max(.78*d[u],v))-v)/(v*w)
            for a in range(3):
                X[i,a]+=c*r[a]*m[i]
                X[k,a]-=c*r[a]*m[k]

def e2(M,goal,dest,body,coat,lateral,prev=None):
    # Unit free mass. Alpha_tilde = compliance / dt^2, dt = 1/24 s.
    y=goal.copy()
    if prev is not None:y+=.38*prev*M.mob[:,None]
    y[M.pin]=dest
    ref=y.copy()
    l=np.zeros(len(M.e));b=np.zeros(len(M.h));g=np.zeros_like(y)
    ids=M.active
    for step in range(6):
        con=np.full((2,len(y),4),1.e4)
        inner=query(y[ids],*body,90.,True)
        outer=query(y[ids],*coat,11.,False)
        inner[:,0]=np.maximum(inner[:,0]-1.50,-5.)
        outer[:,0]=np.maximum(outer[:,0]-1.30,-3.)
        outer[(M.g[ids]<6.) | (outer[:,4]<0) | (outer[:,1:4]@lateral<-.12),0]=1e4
        con[0,ids]=inner[:,:4];con[1,ids]=outer[:,:4]
        xpbd(y,M.mob,M.e,M.d,M.h,M.phi,l,b,ref,g,con,y.copy(),6,.012,.055)
        w=y-goal
        y[ids]=goal[ids]+M.factor(w[ids])
        bounds(y,M.mob,*M.guard,24 if step==5 else 2)
    return y

