from pathlib import Path
import numpy as np,json,sys
R=Path(__file__).resolve().parents[1];T=R/'Temp'
d=np.load(T/'ring541timeline.npz');W=d['p'];F=d['f'];ids=d['ids'];Z=d['ring'];p=W[171];r=Z[171]
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
x,y,z=p.T
def unit(x):return x/np.maximum(1e-15,np.linalg.norm(x,axis=-1,keepdims=True))
def length(v):return np.linalg.norm(v,axis=-1)
q=F[(z[F]<858).all(1)];a=coo_matrix((np.ones(q.size),(q.ravel(),q[:,[1,2,0]].ravel())),shape=(len(p),len(p)));_,l=connected_components(a,directed=False)
j=np.argmin(length(p-[-291,-55,848]));target=l==l[j]
tr=F[target[F].all(1)]
edge=np.unique(np.sort(np.vstack([tr[:,[i,(i+1)%3]]for i in range(3)]),axis=1),axis=0)
R0=r.mean(0);Z0=Z.mean(1);u,_,v=np.linalg.svd((Z-Z0[:,None,:]).transpose(0,2,1)@(r-R0));rot=u@v
V=(W-Z0[:,None,:])@rot+R0
def section(v,o,n):
 aa=v[edge[:,0]];bb=v[edge[:,1]]
 d1=(aa-o)@n;d2=(bb-o)@n;m=(d1*d2<=0)
 return aa[m]+(bb[m]-aa[m])*(d1[m]/(d1[m]-d2[m]))[:,None]

fr=np.load(T/'ring541pose.npz');rf=np.vstack([fr['0845f'],fr['0846f']+112,fr['0847f']+368])
n=unit([.133516,.153949,.979016]);right=unit(np.cross([0.,1.,0.],n));M=np.stack([right,np.cross(n,right),n],1)
def mat(q):
 cx,cy,cz,sx,sy,nx,ny,angle=q;n=unit([nx,ny,1]);x=unit(np.cross([0.,1.,0.],n));y=np.cross(n,x)
 A=M@np.diag([sx,sy,1.])@np.array([[np.cos(angle),np.sin(angle),0.],[-np.sin(angle),np.cos(angle),0],[0.,0.,1.]])@np.stack([x,y,n])
 return A,np.asarray(q[:3]),n
def transform(r,q):
 A,c,n=mat(q)
 return (r-R0)@A+c
