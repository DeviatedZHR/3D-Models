import bpy
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from fabric50 import apply
for g in ('master','game'):
 bpy.ops.wm.open_mainfile(filepath=str(here.parents[1]/'V49'/'Model'/'Blender'/(g+'.blend')))
 im=apply()
 print(len([n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==im]))
 print([p.filepath for p in im.packed_files])
 print('linear',list(im.pixels[:4]),list(im.pixels[3600:3604]))
