from pathlib import Path
import sys,numpy as np,bpy,json
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R/'Tools'))
from base541 import b16,load541,C,out
from fitNeckdraft import L,Rr
from mathutils import Vector
ch=sys.argv[-1]
D=np.load(T/'hoodGeo.npz');A=dict(np.load(T/'hoodAnim.npz'));U=np.load(T/'hoodr6.npz')
v=np.load(T/'rollFinalB1.npy').astype(float)
X=v+np.load(T/('fitNeck'+ch+'.npz'))['delta']
F=D['0937f']
inner=[129,133,138,142,146,151,219,220,223,227,229,236];lip=[132,137,141,145,149,833,218,222,225,226,234,365];ridge=[139,143,147,150,158,834,221,224,230,228,363,366]
P=np.array([inner,lip,ridge])
obs=['0972','Dress','Facing','0940','0938','0939','0943'];W={};R0={}
index=list(dict.fromkeys([171,37,130,160,*range(172)]))
for t in (171,37,130):
 tree=b16.tree(A['0972'][t],D['0972f'])
 for tag,Z in [('base',v),('after',X)]:
  md=np.array([[tree.find_nearest(Vector(vv))[3]for vv in Z[t,I]]for I in P])
  R0[f'{tag}{t}']=md.tolist()
  print(t,tag,'med',np.median(md,axis=1).round(2),'inner',md[0].round(2),'lip',md[1].round(2),flush=True)
for t in dict.fromkeys([171,37,130,160,150,140,139,*range(172)]):
 tr=b16.tree(X[t],F);ct=[len(b16.selfcheck(tr,F))]
 left=[]
 for k in obs:
  a=U[k][t]if k in ['0940','0943']else A[k][t];b=U[k+'f'][index.index(t)] if k in ['0940','0943'] else D[k+'f']
  r=b16.tree(a,b)
  pairs=np.asarray(b16.hits(tr,r),int).reshape(-1,2)
  if len(pairs)>0 and k in ['0938','0939','0943']:
   # Existing designed joins: compare only true additional intersections.
   orig=set(map(tuple,b16.hits(b16.tree(v[t],F),r)))
   pairs=np.array([p for p in pairs if tuple(p)not in orig],int).reshape(-1,2)
  if len(pairs):left.append([k,pairs.tolist()[:4]])
  ct.append(len(pairs))
 W[t]=ct
 if len(left)and t in (171,37,130,160,150,140,139):print(t,left,flush=True)
print('total',np.sum(list(W.values()),0),flush=True)
(T/('fitNeck'+ch+'check.json')).write_text(json.dumps(dict(axes=['self',*obs],I=P.tolist(),rows=W,dist=R0),indent=1),'utf8')

