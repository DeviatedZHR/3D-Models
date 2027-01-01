import sys,pathlib,os,json,math
import bpy,numpy as np
from mathutils import Vector,Matrix,Quaternion
R=pathlib.Path(__file__).resolve().parents[1];P=R.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'V53.7/Tools'))
from case537 import activate,ids,parts,checks,std
def setup(sc,f):
 activate(sc,f);oo=ids(sc);arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE');src=next(a for a in sc.objects if a.type=='ARMATURE' and a.get('pmx537'))
 return oo,arm,src

from case537 import indexed,geom,tree,selfcheck,hits
sys.path.insert(0,str(R/'Tools'));import aux538
bpy.ops.wm.open_mainfile(filepath=str(next((P/'V53.7/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='K2')
oo,arm,src=setup(sc,171)
aux538.apply(sc,oo,src)
def cx(f,n):
 o=oo[n];dg=bpy.context.evaluated_depsgraph_get()
 p,t=geom(o,dg);tri=tree(p,t);z=selfcheck(tri,t)
 if len(z):
  l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  if len(z): print('FAIL',f,n,t[z].tolist()[:15],flush=True);return False
 for tag in ['0972','Dress','0958']:
  q=hits(tri,tree(*geom(oo[tag],dg)))
  if len(q):print('INTER',f,n,tag,len(q),flush=True);return False
 return True
for nm,axis,deg in [('左肩',1,-5),('左腕',1,-16),('右肩',1,5),('右腕',1,16)]:
 activate(sc,171)
 b=src.pose.bones[nm];q=b.rotation_quaternion.copy();a=Vector(np.asarray(b.matrix.to_quaternion().to_matrix()).T[:,axis]);a.normalize()
 for g in (.25,.50,.75,1.0,1.1):
  b.rotation_quaternion=q@Quaternion(a,math.radians(deg*g));bpy.context.view_layer.update()
  for n in ['0940','0937']:cx(str((nm,deg*g)),n)
 b.rotation_quaternion=q;bpy.context.view_layer.update()
print('pulses done',flush=True)
for f in range(172):
 activate(sc,f)
 for n in ['0940','0937']:cx(f,n)
 if f%40==0:print('frame',f,flush=True)
print('done',flush=True)

