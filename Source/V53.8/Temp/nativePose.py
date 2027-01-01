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
bpy.ops.wm.open_mainfile(filepath=str(next((P/'V53.7/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='K2')
oo,arm,src=setup(sc,171)
for u in ['0972','0937','0938','0939','0940','0943','Dress','0973','0960']:
 print(u,oo[u].name,[m.type for m in oo[u].modifiers],len(oo[u].data.vertices))
for a in (arm,src):
 print(a.name,a.hide_get(),a.hide_viewport,a.matrix_world)
 for b in a.pose.bones:
  if b.name in ['左ひざ','左足','左足首','左肩','左腕','左ひじ','左手首','左肩P','左ひざD'] or (b.name.endswith('.L') and not 'Finger'in b.name and not b.name.startswith('RT')):
   print(b.name, b.parent.name if b.parent else '',b.head,b.rotation_mode)

