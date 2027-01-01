import bpy,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
X=np.load(p/'pd.npz')
Q=X['q1'];A=X['p1'];W=X['W'];N=len(W);G=X['g'];F=X['f']
def fn(Q):
 P=Q[G];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);return n/np.linalg.norm(n,axis=1)[:,None]
T=BVHTree.FromPolygons(Q.tolist(),G.tolist(),all_triangles=True)
K=np.array([T.find_nearest(pt)[2] for pt in A[:N]])
base=Q[G[K]]
z=A[:N,2]
frames=[]
for i in ['345','369','339']:
 B=X['q'+i];Y=X['p'+i][:N]
 nm=fn(B)[K]
 dst=np.einsum('ij,ij->i',Y-B[G[K,0]],nm)
 jac=np.array([X[k+i][:N]for k in ['DEF-Thigh_1.L','DEF-Thigh_1.R','DEF-Spine']])
 J=np.einsum('kij,ij->ik',jac,nm)
 frames.append((J[:,:2]-J[:,2:],dst))
 print(i,np.percentile(dst,[0,1,5,50]),(dst<1).sum(),np.percentile(J[:,0]-J[:,2],[0,25,50,75,100]))
M=np.stack([j for j,d in frames],1);d0=np.stack([d for j,d in frames],1)
D=np.zeros((N,2));Z=W[:,[0,4]];allowed=(Z>.0001)
for _ in range(250):
 d=d0+np.einsum('ijk,ik->ij',M,D)
 r=np.minimum(d-1.63,0.)
 grad=np.einsum('ijk,ij->ik',M,r)+6.*D
 D-=grad/((M*M).sum((1,2))[:,None]+6.)
 D=np.maximum(D*allowed,-Z)
 D-=np.maximum(D.sum(1)-W[:,3],0.)[:,None]*Z/(Z.sum(1)[:,None]+1e-10)
 D=np.maximum(D,-Z)
Y=W.copy();Y[:,[0,4]]+=D;Y[:,3]-=D.sum(1);Y=Y.clip(0,1);Y/=Y.sum(1)[:,None]
print('dst',np.percentile(d,[0,1,5,50],axis=0),(d<1).sum(0),'delta',np.percentile(abs(D),[50,90,99,100]))
np.save(p/'ps.npy',Y)
for j,i in enumerate(['345','369','339']):
 B=X['q'+i];V=X['p'+i].copy()
 for k,a in enumerate(['DEF-Thigh_1.L','DEF-Thigh_1.R']):
  V+=(X[a+i]-X['DEF-Spine'+i])*np.tile(D[:,k],2)[:,None]
 t=BVHTree.FromPolygons(B.tolist(),G.tolist(),all_triangles=True)
 u=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
 print(i,'hits',len(u.overlap(t)))
