import bpy,numpy as np,sys,math,json
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parent.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(R/'V52.2/Tools'))
sys.path.insert(0,str(D))
from studio import cam
bpy.ops.wm.open_mainfile(filepath=str(R/'V52.2/Blender/V52.2-基石少女.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
o=next(o for o in s.objects if o.type=='ARMATURE')
d={int(i.name[-4:]):i for i in s.objects if i.type=='MESH' and 'Game_'in i.name}

from relax import *
import sys
bpy.context.view_layer.update()
base=meshes(s)
initial=audit(base)
def compare(g,full=False):
 hits=audit(g)
 for k,(a,b) in hits.items():
  if not full and k in initial and (len(initial[k][0])>=len(a) or k.split('/')[0]==k.split('/')[1]):continue
  i,j=k.split('/')
  coords=g[i][0][g[i][1][a]].reshape(-1,3)
  print(k,len(a),len(initial[k][0]) if k in initial else '-',coords.min(0).round(0),coords.max(0).round(0))
 return hits
def preview(s,key):
 for a in ['0','front']:
  cam(s,a,True)
  s.cycles.samples=2
  s.render.filepath=str(D/'Temp'/('r'+str(key)+'_'+a+'.webp'))
  bpy.ops.render.render(write_still=True)

notes=apply(s);compare(meshes(s))
for a in ['0','high','35','90']:
 cam(s,a,True);s.cycles.samples=2
 s.render.filepath=str(D/'Temp'/('final_'+a+'.webp'))
 bpy.ops.render.render(write_still=True)

