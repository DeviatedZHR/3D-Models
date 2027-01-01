# Independent turn and main take clothing checks, no scene changes saved.
import bpy,math,numpy as np,sys,json
from pathlib import Path
from mathutils import Vector,Euler
p=Path(__file__).resolve().parent
outdir=p.parent/'Review'/'Contact';outdir.mkdir(parents=True,exist_ok=True)
src=p.parent/'基石少女-V43-游戏运行版.blend'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene
C=bpy.data.objects.new('V43 contact inspection',bpy.data.cameras.new('contact'));s.collection.objects.link(C);s.camera=C
C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=10
s.render.resolution_x=900;s.render.resolution_y=690
for k,j in [('resolution_percentage',100),('film_transparent',True),('use_compositing',False),('use_sequencer',False),('use_motion_blur',False),('use_border',False),('use_crop_to_border',False)]:setattr(s.render,k,j)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
s.render.engine='CYCLES'
cp=bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type='CUDA';cp.refresh_devices()
for dv in cp.devices:dv.use=dv.type=='CUDA'
s.cycles.device='GPU' if any(dv.use for dv in cp.devices)else 'CPU'
s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=12;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
s.render.use_persistent_data=True
dg=bpy.context.evaluated_depsgraph_get()
def xyz(n):
 o=s.objects['Game_%04d'%n].evaluated_get(dg)
 pos=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',pos.ravel())
 M=np.asarray(o.matrix_world,'f')
 return pos@M[:3,:3].T+M[:3,3]
poses=[]
for frame in [1344,1058,1192,915,1065,844,1000,1082,893]:
 s.frame_set(frame);bpy.context.view_layer.update()
 L=xyz(848).mean(axis=0);R=xyz(844).mean(axis=0);T=xyz(940).mean(axis=0)
 L1=xyz(941).mean(axis=0);R1=xyz(942).mean(axis=0)
 S=xyz(959).mean(axis=0)-xyz(960).mean(axis=0)
 # Prefer sleeve root span over ankles for direction during the sit/walk
 span=xyz(938).mean(axis=0)-xyz(939).mean(axis=0)
 yaw=math.atan2(span[1],span[0]) if frame==1344 else 0
 print('sample',frame,L,R,T,L1,R1,'yaw',yaw,flush=True)
 for k,az,el in [('front',0,16),('detail',-60 if frame in (1192,1082) else 58,19)]:
  if frame in (844,1000,893,915,1082) and k=='detail':continue
  Rm=Euler((math.pi/2-math.radians(el),0,yaw+math.radians(az))).to_matrix()
  if k=='front':
   point=(L+R)*.5;point[2]-=.015
   C.data.ortho_scale=max(.92,float(np.linalg.norm(R-L))+.41)
   if frame==844:point[2]+=.015;C.data.ortho_scale=1.07
  else:
   point=(R+R1)*.5 if az<0 else L
   C.data.ortho_scale=.61
  C.matrix_world=Rm.to_4x4();C.location=Vector(point)+Rm@Vector((0,0,2.7));s.camera=C
  out=outdir/(str(frame)+'-'+k+'.png')
  poses.append(dict(frame=frame,name=out.name,center=point.tolist(),span=C.data.ortho_scale,yaw=yaw+math.radians(az),pitch=math.radians(el)))
  if out.exists():continue
  s.render.filepath=str(out);bpy.ops.render.render(write_still=True)
(p/'risk-views.json').write_text(json.dumps(poses,indent=2),'utf8')
s.render.use_persistent_data=False
