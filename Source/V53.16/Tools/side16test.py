import sys
from pathlib import Path
rootSide=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(rootSide.parent/'V53.15/Tools'))
from b15 import *
tmp=rootSide.parent/'V53.15/Temp';result=np.load(rootSide/'Tools/side16.npz')
co=np.load(tmp/'C1_coat.npz');dr=np.load(tmp/'C1_dress.npz');D=dr['p'];df=dr['f'];P=co['p'];f=co['f']
r=np.load(tmp/'trace.npz')
a,b=r['s8_171'],r['s7_171']
m=np.concatenate([np.argmin(np.sum((a[None,:,:]-x[:,None,:])**2,2),axis=1)for x in np.array_split(b,24)])
rev=np.unique(m,return_index=True)[1]
w=result['root']
ratio=(P[:,rev[w],2]-D[:,153:154,2]-result['rest']-65.)/(90.-65.)
ratio=np.clip(ratio,0,1);ratio*=ratio*(3.-2*ratio)
for j in [171,37,13,25,33,130,140,150,160,85,0]:
 t=m[f[j]];t=t[t.sum(1)>0]
 td=tree(D[j],df)
 for scal in [0,1]:
  g=(P[j]+result['smooth']+ratio[j,:,None]*result['flow']*scal)[rev]
  tt=tree(g,t);si=selfcheck(tt,t)
  if len(si):
   l,h=t[si[:,0]],t[si[:,1]];si=si[np.linalg.norm(g[l[:,:,None]]-g[h[:,None,:]],axis=3).min((1,2))>.0005]
  sd=hits(tt,td)
  if len(si)or len(sd):
   print(j,scal,'self',len(si),np.unique(t[si.ravel()]).tolist() if len(si)else [],'dress',len(sd),np.unique(t[np.array(sd)[:,0]]).tolist() if len(sd)else [],flush=True)
print('end')
