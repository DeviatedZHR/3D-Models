from pathlib import Path
import bpy,numpy as np,json,sys,runpy
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
v=p.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(v/'v34/master.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True)
print(runpy.run_path(str(p/'apply.py'))['apply'](s),flush=True)
from mathutils import Vector
D=p
for ob in s.objects:
 if ob.type in {'MESH','CURVE'} and max((ob.matrix_world@Vector(x)).z for x in ob.bound_box)<1.16:ob.hide_render=True
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=2;s.cycles.use_denoising=False
s.render.resolution_x=392;s.render.resolution_y=408;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.render.film_transparent=True;s.render.use_border=False;s.render.use_persistent_data=True
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=bpy.data.objects.new('test',bpy.data.cameras.new('test'));s.collection.objects.link(C);s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12;C.data.ortho_scale=.4
p=Vector((0,.007,1.527))
for k,u in [('R',(2,0.,0)),('L',(-2,0.,0)),('R45',(1.4,-1.4,0)),('L45',(-1.4,-1.4,0))]:
 C.location=p+Vector(u);C.rotation_euler=(-Vector(u)).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(D/(k+'.png'));bpy.ops.render.render(write_still=True)
