from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/('V53.'+str(n))/'Tools')for n in range(11,4,-1)]
from base5310 import *
R=Path(__file__).resolve().parents[2]
U=R/'V53.11/Temp'
sc,oo,src=begin(p10,'X1')

import body5311,probe5310,math
from mathutils import Quaternion,Vector
body5311.apply(sc,oo,src)
for m in list(oo['0972'].modifiers):
 if m.type=='MASK':oo['0972'].modifiers.remove(m)
keys='0972 0973 0959 0960 0965 0966 Dress 0940'.split()
def inspect():
 C.view_layer.update()
 obj=parts(oo,C.evaluated_depsgraph_get(),keys)
 v,t=obj['0972'];q,r=obj['0973']
 t=t[(v[t,2].min(1)<1090)&(v[t,2].max(1)>300)&(np.abs(v[t,0]).min(1)<200)]
 a=tree(v,t);b=tree(q,r)
 sh=selfcheck(a,t)
 active={}
 if len(sh):active['self']=sh
 sh=selfcheck(b,r)
 if len(sh):active['short']=sh
 for n in keys[1:]:
  tr=b if n=='0973'else tree(*obj[n])
  hit=hits(a,tr)
  if len(hit):active['s'+n]=hit
  if n in ('Dress','0940'):
   hit=hits(b,tr)
   if len(hit):active['q'+n]=hit
 data={n:len(p)for n,p in active.items()}
 if 'debug' in sys.argv:
  for n,p in active.items():
   ids=np.unique(t[np.array(p)[:,0]])if n[0]=='s' and n!='short' else np.unique(r[np.array(p)[:,0]])
   co=orig[n[0]=='s' and n!='short' and '0972' or '0973'][0][ids]
   print(n,len(p),co.min(0).round(1),co.max(0).round(1),ids[:15])
 return data,obj
orig=parts(oo,C.evaluated_depsgraph_get(),keys)
log={};vals={}
for f in ([0,140,146]+list(range(148,168))+[171] if 'all'not in sys.argv else range(172)):
 activate(sc,f);data,obj=inspect()
 if data or f>=146:
  print(f,data,round(obj['0973'][0][:,2].min(),2),np.array([k.value for k in oo['0972'].data.shape_keys.key_blocks]).round(3),flush=True)
 vals['b'+str(f)]=obj['0972'][0];vals['s'+str(f)]=obj['0973'][0];log[str(f)]=data
np.savez(U/('bodyTest'+sys.argv[-1]+'.npz'),**vals)
extras={}
if 'extra' in sys.argv:
 for side in ('左','右'):
  activate(sc,160);C.view_layer.update()
  bone=src.pose.bones[side+'ひざ'];q0=bone.rotation_quaternion.copy()
  unit=Vector(probe5310.mat(bone).T[:,0]);unit.normalize()
  for val in list(np.linspace(0,10,41))+[0.]:
   bone.rotation_quaternion=q0@Quaternion(unit,math.radians(val))
   data,obj=inspect()
   extras[side+str(val)]=data
   if data:print(side,val,data)
(U/('bodyTest'+sys.argv[-1]+'.json')).write_text(json.dumps(dict(frames=log,extra=extras),ensure_ascii=False),encoding='utf8')
