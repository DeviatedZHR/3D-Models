from pathlib import Path
import numpy as np,json,os
base=Path(__file__).resolve().parent
os.chdir(base)
S=base/'Scratch'
frames=np.r_[701:1277,1301:1398].astype('i')
F={f:i for i,f in enumerate(frames)}
M=dict(np.load(S/'mesh.npz'))
N=np.load(S/'nofit.npz')
O=[844,848,849,850,938,939,940,941,942,944,946,948,951,952,953,955,956]
Cl=[940,944,946]
P={n:M['p'+str(n)].astype('d') for n in O}
I={n:M['i'+str(n)] for n in O}
A={n:np.load(S/(str(n)+'.npy'),mmap_mode='r') for n in O}
pr={t['name']:np.array(t['pivot']) for t in json.loads(Path('../Site/assets/model.json').read_bytes())["rig"]}
H={}
for h,side in [(844,'R'),(848,'L')]:
 a=pr['DEF-Wrist.'+side]; along=pr['DEF-Finger_Middle1.'+side]-a
 H[h]=(P[h]-a)@(along/np.linalg.norm(along))>.015
ci=(P[850][:,2]>.91)
r=P[850][ci,:2];r=r-r.mean(0)
a=A[850][:,ci,:2];a=a-a.mean(1,keepdims=True)
angles=np.arctan2((a[:,:,1]*r[:,0]-a[:,:,0]*r[:,1]).sum(1),(a*r).sum((1,2)))
R=np.tile(np.eye(3),(len(frames),1,1));R[:,0,0]=R[:,1,1]=np.cos(angles);R[:,1,0]=np.sin(angles);R[:,0,1]=-np.sin(angles)
B=A[850][:,ci].mean(1)-np.matmul(P[850][ci].mean(0),R.transpose(0,2,1))
def loc(f,n,x=None):
 i=F[f]
 if x is None:x=A[n][i]
 return (x-B[i])@R[i]
def length(x):return np.linalg.norm(x,axis=-1)
def mm(x):return np.round(x*1000).astype(int)

