import bpy,runpy
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D.parents[1]/'shared/v33/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name)
bpy.context.window.scene=s
g=bpy.data.node_groups.new('34 · 光照方向','ShaderNodeTree')
g.interface.new_socket(name='KeyVector',in_out='OUTPUT',socket_type='NodeSocketVector')
g.interface.new_socket(name='RimLight',in_out='OUTPUT',socket_type='NodeSocketFloat')
o=g.nodes.new('NodeGroupOutput')
o.inputs[0].default_value=(-.41,-.69,.596)
o.inputs[1].default_value=.5
print('scene',s.name)
import numpy as np
for o in s.objects:
 if o.type=='MESH' and '银发' in o.name:
  print(o.name,o.hide_render,o.data.users,[i.name for i in o.users_scene],len(o.data.vertices),o.matrix_world.to_scale()[:],o.matrix_world.to_euler()[:])
  for m in o.data.materials:print(m.name, [(n.type,n.label) for n in m.node_tree.nodes if n.type in ('EMISSION','BSDF_DIFFUSE','BSDF_TRANSPARENT','MIX_SHADER') or n.label.endswith('轮廓边光')])
  for a in o.data.attributes:
   if a.name.startswith('V32'):
    x=np.empty(len(a.data)*3,'f')
    a.data.foreach_get('vector',x)
    print(a.name,np.round(np.percentile(x.reshape(-1,3),[5,50,95],axis=0),3).tolist())
if (D/'apply.py').is_file():print(runpy.run_path(str(D/'apply.py'))['apply'](s))
from mathutils import Vector
for ob in s.objects:
 if ob.type in {'MESH','CURVE'} and max((ob.matrix_world@Vector(x)).z for x in ob.bound_box)<1.16:ob.hide_render=True
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=3;s.cycles.use_denoising=False
s.render.resolution_x=392;s.render.resolution_y=408;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.render.film_transparent=True;s.render.use_border=False;s.render.use_persistent_data=True
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=bpy.data.objects.new('test',bpy.data.cameras.new('test'));s.collection.objects.link(C);s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12;C.data.ortho_scale=.4
p=Vector((0,.007,1.527))
for k,u in [('front',(0,-2.,0)),('right',(1.41,-1.41,0))]:
 C.location=p+Vector(u);C.rotation_euler=(-Vector(u)).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(D/(k+'.png'));bpy.ops.render.render(write_still=True)
