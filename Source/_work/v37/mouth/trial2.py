import bpy,numpy as np,sys,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
v=p.parents[1]/'v36'
bpy.ops.wm.open_mainfile(filepath=str(v/'master.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(1)
o=s.objects['S_actor_endminf_face_01_lod0']
R=s.objects['RIG_FEMEND_HEAD']
a=runpy.run_path(str(p/'apply2.py'))
ctrl=bpy.data.objects.new('mouthctrl',None);s.collection.objects.link(ctrl)
for k in a['KEYS']:ctrl[k]=0.
print(a['apply'](s,ctrl))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=1;s.cycles.use_denoising=False;s.render.resolution_x=180;s.render.resolution_y=100;s.render.resolution_percentage=100;s.render.film_transparent=True;s.render.use_persistent_data=True;s.render.use_compositing=False;s.render.use_border=False;s.render.image_settings.file_format='PNG'
C=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'));s.collection.objects.link(C);s.camera=C;C.data.type='ORTHO';C.data.ortho_scale=.048;C.location=(0,-2.7,1.454);C.rotation_euler=(np.pi/2,0,0);C.data.clip_start=.01
for l in ('joy','aa','oh','surprise','ee'):
    for k in a['KEYS']:ctrl[k]=float(k==l)
    ctrl.update_tag();bpy.context.view_layer.update()
    print(l,R.pose.bones['ACT-JawOpen'].location,list(o.data.shape_keys.key_blocks)[-8+a['KEYS'].index(l)].value if l!='neutral' else 0,flush=True)
    s.render.filepath=str(p/(l+'2.png'));bpy.ops.render.render(write_still=True,scene=s.name)
