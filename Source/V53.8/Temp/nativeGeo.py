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
from case537 import indexed,geom,tree,selfcheck
bpy.ops.wm.open_mainfile(filepath=str(next((P/'V53.7/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='K2')
oo,arm,src=setup(sc,171)
for name,degree,n in [('左肩',-5,'0940'),('左腕',-16,'0940'),('右肩',5,'0937')]:
 o=oo[n]
 activate(sc,171)
 g=bpy.context.evaluated_depsgraph_get()
 r,fr,loc=indexed(o,g)
 b=src.pose.bones[name];q=b.rotation_quaternion.copy()
 a=Vector(np.asarray(b.matrix.to_quaternion().to_matrix()).T[:,1]);a.normalize()
 b.rotation_quaternion=q@Quaternion(a,math.radians(degree));bpy.context.view_layer.update()
 v,f=geom(o,g);z=selfcheck(tree(v,f),f);p,fx,ix=indexed(o,g)
 print(name,n,len(v),len(p),len(z),f[z].tolist()[:10],fx[z].tolist()[:10])
 for j in np.unique(f[z]):
  m=np.flatnonzero(ix==j);nearby=np.flatnonzero(np.linalg.norm(v-v[j],axis=1)<.1)
  print(j,m.tolist(),nearby.tolist(),v[j].round(3),r[m[0]].round(3))
 np.savez(R/'Temp'/('native'+name+'.npz'),p=p,ix=ix,v=v,f=f,z=z,fr=fr,r=r)
 b.rotation_quaternion=q;bpy.context.view_layer.update()

