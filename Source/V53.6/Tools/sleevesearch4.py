from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
home=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(home/'Tools'),str(home.parent/'V53.5/Tools')]
from build535 import *
from hit535 import tree,selfcheck
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]

d=np.load(home/'Temp/sleeveexpose3.npz')
fr=[0,119,120,123,126,130,138,142,148,150,154,158,159,160,162]
for n,centers in [('0937',[495,625,631,637]),('0938',[139]),('0939',[808,922])]:
 p=d[n+'p0'];pp=np.array([d[n+'p'+str(f)]for f in fr])
 for center in centers:
  r=k.lens(p-p[center])
  adj=r<26;mu=pp[:,adj].mean(1,keepdims=True)
  c=pp[:,adj]-mu
  u,w,vh=np.linalg.svd(c[0].T@c)
  R=u@vh
  faces=[]
  for f in fr:
   t=d[n+'t'+str(f)]
   faces.append(t[(r[t]<18.).any(1)])
  def score(zz):
   h=0
   for i,t in enumerate(faces):
    g=selfcheck(tree(zz[i],t),t)
    if len(g):
     a,b=t[g[:,0]],t[g[:,1]];h+=int((np.linalg.norm(zz[i,a[:,:,None]]-zz[i,b[:,None,:]],axis=-1).min((1,2))>.0005).sum())
   return h
  base=score(pp)
  if not base:continue
  best=base;answer=None
  for ix in [center]+list(np.argsort(r)[1:10]):
   group=np.where(k.lens(p-p[ix])<.001)[0]
   for amp in [.21,.53,1.,1.7,2.5]:
    for j in np.concatenate([np.eye(3),-np.eye(3)]):
     z=pp.copy();z[:,group,:]+=(j*amp@R)[:,None,:]
     s=score(z)+amp*.22
     if s<best:answer=(group,(j*amp),z,s);best=s
    if best<1.:break
   if best<1.:break
  if answer:
   i,v,pp,s=answer;print(n,i.tolist(),v.tolist(),base,s,flush=True)
