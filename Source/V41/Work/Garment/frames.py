from pathlib import Path
import json,bpy,sys,math
from mathutils import Matrix,Vector
import numpy as np
p=Path(__file__).resolve().parent;out=p.parents[1]/'Review/garment';rt=p.parents[2]
cams=json.loads((out/'camera.json').read_text())
def load(k):
 src=rt/('基石少女-V40-'+('制作母版' if k=='A' else '游戏运行版')+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith(('01','40')));bpy.context.window.scene=s
 print('scene',k,s.name,s.frame_start,s.frame_end,s.render.fps,flush=True)
 s.frame_set(1)
 return s
def inspect(k,s):
 dg=bpy.context.evaluated_depsgraph_get()
 rows=[]
 for o in s.objects:
  if o.type not in ('ARMATURE','MESH','LIGHT'):continue
  e=o.evaluated_get(dg);m=e.data;anim=o.animation_data.action if o.animation_data else None
  row=dict(name=o.name,kind=o.type,hide=o.hide_render,props={key:str(o[key])[:95]for key in o.keys()if key!='_RNA_UI'},action=anim.name if anim else None,action_span=list(anim.frame_range) if anim else None)
  if o.type=='MESH':
   x=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel());w=np.array(e.matrix_world);y=x@w[:3,:3].T+w[:3,3]
   if not len(y):continue
   row.update(n=len(x),tri=len(m.loop_triangles),mats=[ma.name if ma else None for ma in m.materials],min=y.min(0).round(3).tolist(),max=y.max(0).round(3).tolist())
  if o.type=='ARMATURE':row.update(bones=[b.name for b in o.pose.bones])
  rows.append(row)
 (p/(k+'_objects.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
def render(k,s,zoom=False):
 lamp=bpy.data.objects['13 · Studio'];lamp['StudioBacklight']=1.;lamp.update_tag()
 s.render.engine='CYCLES';cp=bpy.context.preferences.addons['cycles'].preferences
 cp.compute_device_type='CUDA';cp.refresh_devices()
 for dv in cp.devices:dv.use=dv.type=='CUDA'
 s.cycles.device='GPU'if any(d.use for d in cp.devices)else 'CPU'
 s.cycles.samples=16 if zoom else 8;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 s.render.use_persistent_data=True;s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
 C=bpy.data.objects.new('V41·接触复核',bpy.data.cameras.new('V41·接触复核'));s.collection.objects.link(C);s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
 s.render.use_motion_blur=False;s.render.use_file_extension=True;s.render.use_sequencer=False;s.cycles.denoising_use_gpu=True
 s.render.image_settings.compression=26;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=12
 for fi,cam in cams.items():
  if k=='A'and not cam['master']:continue
  f=int(fi);dest=out/(f'{k}_{f:04d}_detail.png' if zoom else f'{k}_{f:04d}.png')
  if dest.exists()and dest.stat().st_size>6000:continue
  s.frame_set(f);s.render.resolution_x=cam['width'];s.render.resolution_y=cam['height'];C.data.ortho_scale=cam['height_m']
  z=Vector(cam['position'])-Vector(cam['target']);z.normalize();y=Vector(cam['up']);x=y.cross(z)
  C.matrix_world=Matrix([x,y,z]).transposed().to_4x4();C.location=Vector(cam['position']);s.camera=C
  s.render.filepath=str(dest)
  bpy.ops.render.render(write_still=True,scene=s.name)
 s.render.use_persistent_data=False
if __name__=='__main__':
 for k in sys.argv[-1]:
  s=load(k);inspect(k,s);render(k,s)
