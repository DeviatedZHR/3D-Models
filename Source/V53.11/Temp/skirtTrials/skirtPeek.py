from pathlib import Path
import sys,os
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'Tools'),str(P.parent/'V53.10/Tools')]
from base5310 import *
U=P/'Temp'

s,oo,src=begin(p10,'X1')
def info(f):
 activate(s,f);dg=C.evaluated_depsgraph_get()
 out={}
 if f==0:
  for sid,o in oo.items():
   p,t=geom(o,dg)
   if len(p)and p[:,2].min()<1060 and p[:,2].max()>645:
    print(sid,o.name,len(o.data.vertices),len(p),p.min(0).round(1),p.max(0).round(1),[m.type for m in o.modifiers if m.show_viewport], np.array(o.matrix_world).round(3).reshape(-1).tolist() if sid=='Dress' else '')
  print([b.name for b in src.pose.bones if '足' in b.name])
 for side in ['左','右']:
  b=src.pose.bones[side+'足D'];r=src.pose.bones['下半身']
  print(f,side,'d',np.array(src.matrix_world@b.head).round(4), 'rot',np.round(np.array(b.matrix.to_quaternion().rotation_difference(r.matrix.to_quaternion())),3),'local',np.round(np.array(b.matrix_basis.to_quaternion()),3))
for f in [0,37,130,140,144,147,149,150,152,154,156,160,163,167,169,171]:info(f)

