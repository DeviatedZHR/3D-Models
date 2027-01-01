from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
T=ROOT541/'Temp'

from mathutils import Vector
D=np.load(T/'wireBase.npz');weights=np.load(ROOT541/'Tools/cuff541.npz')
S={}
for k in ('0941','0942','0938','0939','0955','0956','0935','0936'):
 ob=o[k];print(k,ob.name,ob.matrix_world[:],len(ob.data.vertices),len(ob.data.loops),[m.name for m in ob.modifiers],flush=True)
 print('warp',np.unique(weights[k+'mix'],return_counts=True) if k+'mix' in weights else'')
print('anchors',weights['0942anchors'])
f=D['0956f']
for j in [171,37,122,130,160,0,1,85]:
 s.frame_set(j);dg=C.evaluated_depsgraph_get();P,F=b16.geom(o['0956'],dg)
 print('Frame',j)
 for k in ('0942','0939','0936'):
  v,f=b16.geom(o[k],dg);tr=b16.tree(v,f)
  for n,(a,b) in enumerate([(0,166),(166,238),(238,695),(695,882),(882,944),(944,1066)]):
   ids=F[(F.min(1)>=a)&(F.max(1)<b)]
   hits=np.asarray(b16.hits(b16.tree(P,ids),tr),int).reshape(-1,2)
   ds=np.array([tr.find_nearest(Vector(p))[3]for p in P[a:b]])
   if len(hits) or j==171:print(k,n,a,b,len(hits), np.percentile(ds,[0,50,100]).round(1),P[a:b].mean(0).round(1))
 if j==171:
  print('edges',D['0956f'][(D['0956f'].min(1)<238)&(D['0956f'].max(1)>=238)])
  print('attributes',o['0956'].data.attributes.keys())
 print(flush=True)

