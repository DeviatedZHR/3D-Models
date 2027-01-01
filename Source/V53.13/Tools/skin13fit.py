import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from skin13base import *
def step(a,b,u):
 t=np.clip((u-a)/(b-a),0,1);return t*t*(3-2*t)
sel=(z>1100)&(z<1398)
A0=(z>1150)&border&(abs(x)>42)&(z<1370)
t=np.flatnonzero(sel)
sides=(abs(x)>78)&(abs(y)<85)&(z>1160)&(z<1370)
upper=(z>1145)&(z<1365)
core=step(1100,1143,z)*step(1393,1364,z)
target=.74-.41*border
idx=np.arange(len(z));edgeflag=np.zeros(len(z),bool)
adj=np.zeros((len(z),len(z)),bool);adj[E[:,0],E[:,1]]=True;adj[E[:,1],E[:,0]]=True
cf=dict(np.load(T/'Z1_coat.npz'))
def evals(v,f,i,mask):
 v=v[f]
 return v
def prep():
 near=np.zeros_like(D);front=np.zeros((len(D),len(z)));normal=np.zeros_like(D)
 for i,(d,p)in enumerate(zip(D,P)):
  t0=tree(p,k.T)
  res=[t0.find_nearest(q)for q in d[t]]
  q=np.array([a[0][:]for a in res]);n=np.array([a[1][:]for a in res]);dist=np.array([a[3]for a in res])
  near[i,t]=q-d[t];front[i,t]=dist
  normal[i,t]=n
 np.savez(U/'skin13near.npz',dp=near,d=front,n=normal)
if not (U/'skin13near.npz').exists():prep()
data=np.load(U/'skin13near.npz')
dp=data['dp'];dist=data['d']
dv=dp*(np.clip(dist-target,0.,5.)/np.maximum(dist,.001))[...,None]
def precompute(fr):
 vv=[]
 for i in fr:
  dd=D[i]
  m=(dd[F,2].max(1)>dd[t,2].min()-20)
  p=P[i];f=k.T[(p[k.T,2].max(1)>dd[t,2].min()-20)&(p[k.T,2].min(1)<dd[t,2].max()+20)]
  cy,cyf=cf['p'][i],cf['f'][i]
  cf1=cyf[(cy[cyf,2].max(1)>dd[t,2].min()-20)]
  vv.append((i,F[m],tree(p,f),tree(cy,cf1)))
 return vv
def checks(vv,W):
 bad=np.zeros(len(z),int);counts=np.zeros(3,int);example=[]
 for i,g,bod,blue in vv:
  p=D[i]+dv[i]*W[:,None];dr=tree(p,g)
  h=selfcheck(dr,g);a=len(h)
  if len(h):
   h=h[np.linalg.norm(p[g[h[:,0]]][:,:,None]-p[g[h[:,1]]][:,None,:],axis=-1).min((1,2))>.0005]
   if len(h):
    counts[0]+=len(h);np.add.at(bad,g[h].reshape(-1),1)
    if len(example)<8:example.append((i,'self',g[h[0]].tolist()))
  for j,r in enumerate([bod,blue]):
   h=hits(dr,r)
   if len(h):
    counts[1+j]+=len(h);np.add.at(bad,g[h[:,0]].reshape(-1),1)
    if len(example)<8:example.append((i,j,g[h[0,0]].tolist()))
 return bad,counts,example
if __name__=='__main__':
 W=core.copy()
 frames=[0,37,85,130,150,160,171,13,43,77,81,89,105,120]
 print('start',np.sum(A0),np.percentile(dist[:,A0],[0,5,50,95,100]),flush=True)
 vv=precompute(frames)
 for loop in range(30):
  bad,ct,ex=checks(vv,W)
  b=bad>0
  print(loop,ct,b.sum(),np.sum(A0&b),np.sum(upper&b),ex[:2],flush=True)
  if not b.any():
   if len(vv)<172:
    vv=precompute(range(172))
    continue
   break
  W[b]*=.77
  W[adj[b].any(0)]*=.984
 W[W<.001]=0
 print('final side',np.percentile(W[A0],[0,5,50,99,100]),flush=True)
 for tag,sel in [('armhole',A0),('side',sides),('upper',upper)]:
  print(tag, np.percentile(dist[:,sel],[0,50,95,99,100]),np.percentile((dist-np.linalg.norm(dv,axis=-1)*W)[:,sel],[0,50,95,99,100]),flush=True)
  print('exceptions',[[int(i),round(float(W[i]),3),D[0,i].round(1).tolist()]for i in np.flatnonzero(sel&(W<.4))][:5],flush=True)
 np.save(Path(__file__).with_name('skin13gain.npy'),np.c_[W,target])
