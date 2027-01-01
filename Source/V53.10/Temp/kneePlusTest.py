"""Blender -b --factory-startup --disable-autoexec -P V53.10/Temp/kneePlusTest.py -- all
Reads X1 and evaluates both legs in memory. Applies the reserve only when missing.
"""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'V53.10/Tools'),str(R/'V53.9/Tools'),str(R/'V53.8/Tools')]
from ctx538 import *
import probe5310,math
from mathutils import Quaternion,Vector
R=Path(__file__).resolve().parents[2]
sc,oo,src=begin(next((R/'V53.10/Blender').glob('*.blend')),'X1')
for f in [0,150,154,156,158,160,162]:
 activate(sc,f)
 a,b=[src.pose.bones['左'+t].matrix.to_quaternion()for t in ['足D','ひざD']]
 print(f,'bend',a.rotation_difference(b).angle*180/math.pi)
activate(sc,0)
key=['0972','0959','0960','0965','0966']
existing=any('膝后深屈缓冲'in m.name for m in oo['0972'].modifiers)
if 'old' not in sys.argv and not existing:
 import kneePlus5310
 kneePlus5310.apply(sc,oo,src)
def partsnow():
 C.view_layer.update()
 return parts(oo,C.evaluated_depsgraph_get(),key)
def inspect(a):
 p,t=a['0972'];t=t[(p[t,2].min(1)<860)&(p[t,2].max(1)>230)&(np.abs(p[t,0]).min(1)<200)]
 tr=tree(p,t);sh=selfcheck(tr,t);e=[len(sh)]
 for lab in key[1:]:
  q,r=a[lab]
  qq=tree(q,r)
  seq=hits(tr,qq);e.append(len(seq))
  if len(seq):
   print(lab,'hits',len(seq),flush=True)
   u=np.unique(r[seq[:,1]].ravel());print(u, orig[lab][0][u].round().min(0),orig[lab][0][u].round().max(0))
   y=np.unique(t[seq[:,0]].ravel());print('leg',orig['0972'][0][y].round().min(0),orig['0972'][0][y].round().max(0),flush=True)
  if lab in ('0959','0960'):e.append(sum(int(np.min(np.linalg.norm(q[r[i],None]-q[r[j]],axis=-1))>.0005)for i,j in selfcheck(qq,r)))
 return e
orig=partsnow()
extra={}
for side in ('左','右'):
 extra[side]=[]
 activate(sc,160);C.view_layer.update()
 bone=src.pose.bones[side+'ひざ'];q0=bone.rotation_quaternion.copy()
 unit=Vector(probe5310.mat(bone).T[:,0]);unit.normalize()
 for f in list(np.linspace(0,10,41))+[0.]:
  bone.rotation_quaternion=q0@Quaternion(unit,math.radians(f))
  ob=partsnow()
  a,b=[src.pose.bones[side+t].matrix.to_quaternion()for t in ['足D','ひざD']]
  print(f,'bend',a.rotation_difference(b).angle*180/math.pi)
  ev=inspect(ob);extra[side].append([float(f),*ev]);print(side,f,ev,flush=True)
  if f==10. and 'save_overlap' in sys.argv:
   np.savez(R/'V53.10/Temp'/('kneeOverlap'+side+sys.argv[-1] +'.npz'), **{s+label:ar for s in key for label,ar in zip(('p','f','q'),[*ob[s],orig[s][0]])})
if 'all' in sys.argv:
 res=[]
 for f in range(172):
  activate(sc,f)
  a=inspect(partsnow());res.append(a)
  if any(a)or f%30==0:print(f,a,flush=True)
 print('totals',np.sum(res,0),flush=True)
 import json,hashlib
 (R/'V53.10/Audit/kneePlus5310.json').write_text(json.dumps(dict(script=hashlib.sha256((R/'V53.10/Tools/kneePlus5310.py').read_bytes()).hexdigest(),existing_in_file=existing,method='X1 plus posterior reserve. Project timeline and 0 to +10 degrees X in 0.25 degree steps on each knee PMX source at F160. First entry in each extra row is the additional angle.',fields=['leg_self','skin0959','0959self','skin0960','0960self','skin0965','skin0966'],frames=res,extra=extra),ensure_ascii=False,indent=1),encoding='utf8')

