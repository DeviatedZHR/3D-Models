import numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
folder=root=Path(__file__).resolve().parents[1]
R=root/'Temp'
a=np.load(R/'trace.npz')
b=np.load(R/'raw.npz')
p=a['s32_171'];t=a['t32_171'];q=a['s32_37']
v=b['v'].astype(float);d=b['d'].astype(float)
m=cKDTree(a['s8_171']).query(a['s7_171'])[1]
idx=cKDTree(d[171]).query(p)[1]
def soft(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
x,y,z=p.T;X=abs(x)
def G(x,y,z,w,h,l):return np.exp(-((X-x)/w)**2-((p[:,1]-y)/h)**2-((p[:,2]-z)/l)**2)
def trial():
 # Anchoring across connected side panels and return folds.
 front=soft((-y-43)/44)*soft((146-X)/48)
 core=soft((z-1140)/65)*soft((1360-z)/56)*front
 wing=soft((z-1115)/50)*soft((1390-z)/75)*soft((138-X)/40)
 w=.56*core*soft((X-6)/25)*soft((124-X)/30)*soft((-y-70)/26)
 target=p.copy()
 target[:,1]+=7.6*G(46,-129,1188,55,62,31)-.65*G(50,-136,1286,32,36,33)+4.6*G(39,-116,1134,46,53,50)-1.8*G(44,-142,1238,35,34,18)
 target[:,1]+=1.6*G(51,55,1265,60,30,58)
 bias=target-v[171]
 bias*=(front*soft((z-1078)/72)*soft((110-X)/27)*soft((1310-z)/24)*soft((-y-53)/30))[:,None]
 bias*=soft((X-10)/17)[:,None]
 bias[:,1]+=1.6*G(49,52,1265,54,46,61)
 bias[[430,1497,1498],0]-=[1.25,1.25,.5]
 bias[[298,302,304,305,307,308],1]-=[.6,1.1,1.2,.75,.45,.45]
 bias[:,1]+=4.2*G(55,-116,1110,43,43,46)*soft((z-1078)/23)*soft((-y-72)/28)
 ind=idx.copy()
 return w,bias,ind
def solve():
 w,bias,ind=trial()
 v0=v[171]
 B=bias*(soft((z-1080)/48)*soft((1400-z)/40))[:,None]
 root1=np.argmin(np.linalg.norm(p-[130,-60,1274],axis=1))
 root=np.where(x<0,122,root1)
 mv=v[:,root,0]-v0[root,0]-d[:,153:154,0]+d[171,153,0]
 arm=soft((np.sign(x)*mv-3)/24)
 res=B+v+(d[:,ind]-d[171,ind]-(v-v0))*w[None,:,None]*arm[:,:,None]
 np.savez(R/'solve.npz',p=res.astype('f'))
 np.savez(globals()["folder"]/'Tools/fit15.npz',root=root[m],sign=np.sign(x[m]),restx=(v0[root,0]-d[171,153,0])[m],bias=B[m],idx=ind[m],ref=(v0-d[171,ind])[m],weight=w[m])
 for g in [p,v[171],res[171]]:
  f=t[(abs(p[t].mean(1)[:,0])<97)&(p[t].mean(1)[:,1]<-73)&(p[t].mean(1)[:,2]>1150)&(p[t].mean(1)[:,2]<1320)]
  h=np.roll(f,-1,axis=1);A=np.linalg.norm(np.cross(g[f[:,1]]-g[f[:,0]],g[f[:,2]]-g[f[:,0]]),axis=1)
  u=q if g is p else (v[37]if np.array_equal(g,v[171]) else res[37])
  l=np.linalg.norm(g[f]-g[h],axis=-1)
  k=np.linalg.norm(u[f]-u[h],axis=-1)/np.maximum(l,1)
  print(np.percentile(k[l>1],95),100*A[((k>1.2)&(l>1)).any(1)].sum()/A.sum())
if __name__=='__main__':solve()
