import sys,json,bpy,runpy
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v37/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
need=['双折领巾','挂领刺绣','立领与','胸针','银星冠片','蓝缎飘带','肩部翻领','钴蓝开襟','挂颈内裙']
items=[o for o in s.objects if o.type=='MESH' and not o.hide_render and any(v in o.name for v in need)]
def xyz(o,e=True):
 if e:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 M=np.array(o.matrix_world);P=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get("co",P.ravel())
 return 1000*(P@M[:3,:3].T+M[:3,3])
def faces(o,e=True):
 if e:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 F=np.empty((len(o.data.loop_triangles),3),'i');o.data.loop_triangles.foreach_get("vertices",F.ravel())
 return F

from mathutils import Euler,Vector
import math
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=3;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.render.use_persistent_data=True;s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
s.render.resolution_x=568;s.render.resolution_y=564
for k,frame,ct,sc,az,el in [('new',1,(0,-.095,1.26),.36,0,2),('bend',325,(0,-.08,1.26),.528,30,10)]:
 if k=='new':print(runpy.run_path(str(p/'apply.py'))['apply'](s),flush=True)
 s.frame_set(frame)
 C=s.camera;C.data.ortho_scale=sc
 R=Euler((math.radians(90-el),0.,math.radians(az))).to_matrix()
 C.matrix_world=R.to_4x4();C.location=Vector(ct)+R@Vector((0,0,2.7));s.render.filepath=str(p/(k+'.png'))
 bpy.ops.render.render(write_still=True,scene=s.name)

