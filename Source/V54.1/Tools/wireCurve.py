from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from scipy.optimize import minimize,least_squares
T=Path(__file__).resolve().parents[1]/'Temp'
Q=np.load(T/'wireBase.npz');L=np.load(T/'wireLabel.npy')
cfg=np.load(T.parent/'Tools/cuff541.npz')
k='0956';f=Q[k+'f'];m=cfg['0956mix']<.5
v=Q[k];idx=np.where(m)[0]
w=Q['0942'];faces=Q['0942f'];tri=w[faces]
mask=(m[f]).all(1);ff=f[mask]
ids=np.unique(ff)
norm=lambda x:np.linalg.norm(x,axis=-1)
unit=lambda x:x/np.maximum(norm(x)[...,None],1e-12)
dot=lambda x,y:np.sum(x*y,axis=-1)
G=tri.mean(1);T0,T1,T2=tri.transpose(1,0,2);FN=unit(np.cross(T1-T0,T2-T0))
A=cfg['0942I'];c0=w[A].mean(0);ax=unit(np.array([-.30,-.21,-.93]));c=c0+ax*31
r=G-c
print('normal dot center',np.percentile(dot(r,FN),[0,5,25,50,75,100]))
def radial(p):return p-c-dot(p-c,ax)[...,None]*ax
if __name__=='__main__':
 fw=np.sort(ff[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1)
 e,ct=np.unique(fw,axis=0,return_counts=True)
 print('border',len(e[ct==1]),'small',len(ids))
 for j in [0,1,8,9,7]:
  a=(L[e[:,0]]==j)&(ct==1)
  b=np.unique(e[a]);print(j,b,len(b))
 print('C',c,'n',ax)
 print('towards sleeve centers',w[375:].mean(0),w[:297].mean(0))

