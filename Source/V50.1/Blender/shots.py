from pathlib import Path
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from asset import *
from mathutils import Vector,Quaternion
from compose import split,offsets
parts=[int(k.split('_')[1])for k in split.files]+[943,972,973,974,975]
def indices(k):
 if k in [972,973,974,975]:return None
 key='Game_%04d'%k
 if k==943:return cfg['ranges']['943'][0],mapper(k)
 return offsets[key],split[key]
def unpack(arr,k,stream):
 if k>=972:return arr[stream+str(k)],0.
 j,mp=indices(k)
 data=arr[stream][j:j+len(mp)]
 ids,first=np.unique(mp,return_index=True)
 assert np.array_equal(ids,np.arange(len(ids)))
 basis=data[first]
 return basis,float(np.linalg.norm(basis[mp]-data,axis=1).max()*1e3)
def camera(s):
 s.render.engine='CYCLES'
 s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('B501_SAMPLES','5'));s.cycles.use_denoising=True
 s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=10
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
 s.render.film_transparent=True;s.render.resolution_percentage=100
 s.render.use_border=False;s.render.use_compositing=False;s.render.use_sequencer=False
 s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
 s.render.threads_mode='FIXED';s.render.threads=3
 s.render.use_persistent_data=True
 c=bpy.data.cameras.new('501 camera');o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o)
 c.type='PERSP';c.sensor_fit='HORIZONTAL';c.clip_end=60;c.clip_start=.01
 return o
def render(s,o,key,out):
 c=read(V/'Browser/camera.json')[key]
 for name in ['sensor_width','lens','shift_x','shift_y']:setattr(o.data,name,c[name])
 o.location=c['eye'];o.rotation_euler=(Vector(c['target'])-o.location).to_track_quat('-Z','Y').to_euler()
 s.camera=o
 s.render.resolution_x=c['width'];s.render.resolution_y=c['height'];s.render.filepath=str(out)
 bpy.context.view_layer.update()
 bpy.ops.render.render(write_still=True,scene=s.name)
 return digest(out)
def setdisp(o,d):
 key='V501 / local offsets'
 m=o.modifiers.get(key)
 if m is None:
  me=bpy.data.meshes.new(o.name+' / local offsets')
  me.from_pydata(d.tolist(),[],[]);me.update()
  src=bpy.data.objects.new(me.name,me)
  append_stitch(o,src,np.arange(len(me.vertices)))
  m=o.modifiers[-1];m.name=key
  # Add the candidate's per-index displacement to the live Blender skin.
  # Run it before inherited seam sync so no contact delta transfers twice.
  others=[i for i,item in enumerate(o.modifiers)if item.name.startswith('50 · 缝合')]
  if others:o.modifiers.move(len(o.modifiers)-1,others[0])
  m=o.modifiers[key]
 else:
  src=next(n.inputs['Object'].default_value for n in m.node_group.nodes if n.type=='OBJECT_INFO')
  src.data.vertices.foreach_set('co',np.asarray(d,'f').ravel())
  src.data.update();src.update_tag()
 n=next(n for n in m.node_group.nodes if n.type=='SET_POSITION')
 where='Offset'
 for x in ['Position','Offset']:
  if x!=where and n.inputs[x].is_linked:
   link=n.inputs[x].links[0];out=link.from_socket
   m.node_group.links.remove(link)
   m.node_group.links.new(out,n.inputs[where])
 m.show_render=True;m.show_viewport=True
def off(scene,role):
 for k in parts:
  o=obj(scene,role,k)
  m=o.modifiers.get('V501 / local offsets')
  if m:m.show_viewport=False;m.show_render=False
def diff(a,b):return float(np.linalg.norm(a-b,axis=1).max()*1e3)
def run(role,keys,pilot):
 src=(models if pilot else D)/(role+'.blend')
 dest=D/('Test' if pilot else 'Render')
 dest.mkdir(exist_ok=True)
 s=load(src)
 if not pilot:
  info=read(D/(role+'-build.json'))
  assert digest(src)==info['sha256'] and digest(V/'patch.npz')==info['patch_sha256']
 catalog={r['id']:r for r in read(root/'Motion/catalog.json')['clips']}
 binding=read(motion/(role+'-bindings.json'))
 # The solved packet already contains Fit on legacy frames. Keep face/head/hair
 # and bone animation, withhold old garment Fit actions and V44 contact nodes.
 held=[]
 for k in parts:
  group=additional(s,role,k) if k<972 else [obj(s,role,k)]
  for ob in group:
   sk=ob.data.shape_keys
   if sk:
    held.append(sk.name)
    if k==947:
     if sk.animation_data:
      for dr in sk.animation_data.drivers:
       if '44 ·' in dr.data_path:dr.mute=True
     for kb in sk.key_blocks[1:]:kb.value=0.

   for mod in ob.modifiers:
    if mod.name.startswith('44 ·'):
     mod.show_render=mod.show_viewport=False
 binding['bindings']=[row for row in binding['bindings'] if not (row['collection']=='shape_keys' and row['owner'] in held)]
 install_actions(s,role,binding)
 arm=s.objects['Keystone' if role=='game' else '47 · 运行姿态参考 156']
 if role=='master':
  c=s.objects[ctrl];c[pack.GW]=1.;c.update_tag()
 cam=camera(s)
 rec={'role':role,'file':src.name,'sha':digest(src),'frames':{}}
 for key in keys:
  clip,number=key.split('-')
  info=catalog[clip]
  f=int(number) if clip=='legacy' else info['timeline'][0][0]+int(number)-1
  seq=next(j for j,z in enumerate(i for a,b in info['timeline']for i in range(a,b+1)) if z==f)
  take=root/info['path'];assert digest(take)==info['sha256']
  stream=np.fromfile(take,'<f4').reshape(-1,156,7)[seq]
  frame=(V/('Pilot' if pilot else 'Frames')/(key+'.npz'))
  xyz=dict(np.load(frame))
  off(s,role)
  native={}
  if role=='master':
   # Record the unaligned control rig separately. Its helper-joint set differs from 156.
   c[pack.GW]=0.;c.update_tag();s.frame_set(f);bpy.context.view_layer.update()
   native['control_seams']=checks(s,role)
   native['control_to_raw_mm']={k:diff(evaluated(obj(s,role,k)),unpack(xyz,k,'oldraw'if pilot else 'raw')[0])for k in K}
   c[pack.GW]=1.;c.update_tag()
  s.frame_set(f);bpy.context.view_layer.update()
  pose=arm.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose
  bp=np.array([pose.bones[n].matrix.translation[:] for n in BN])
  rz=np.array([np.asarray((pose.bones[n].matrix@arm.data.bones[n].matrix_local.inverted()).to_3x3())for n in BN])
  bz=np.array([np.asarray(Quaternion((w,x,y,z)).to_matrix())for x,y,z,w in stream[:,:4]])
  stats=rec['frames'][key]=dict(frame=f,frame_sha=digest(frame),bones_mm=diff(bp,stream[:,4:]),bones_rot_error=float(np.max(abs(rz-bz))),native_gap=checks(s,role),native_mm={},final_mm={},merged_glb_error={})
  stats.update(native)
  meshes={};deltas={}
  stats['packet_mode']='independent-add'
  for k in parts:
   o=obj(s,role,k)
   raw,_=unpack(xyz,k,'oldraw' if pilot else 'raw')
   x,stats['merged_glb_error'][k]=unpack(xyz,k,'oldfinal' if pilot else 'final')
   actual=evaluated(o)
   assert len(actual)==len(x),(o.name,len(actual),len(x))
   stats['native_mm'][k]=diff(actual,raw)
   meshes[k]=x;deltas[k]=x-raw
  print('RAW',key,stats['bones_mm'],stats['bones_rot_error'],[(k,round(stats['native_mm'][k],5))for k in K],flush=True)
  for k,x in deltas.items():setdisp(obj(s,role,k),x)
  bpy.context.view_layer.update()
  stats['final_gap']=checks(s,role)
  for k,x in meshes.items():stats['final_mm'][k]=diff(evaluated(obj(s,role,k)),x)
  print('FULL',key,max(stats['final_mm'].values()),max(v['max_mm']for v in stats['final_gap'].values()),flush=True)
  write(dest/(role+'-shots.json'),rec)
  if not os.environ.get('B501_NORENDER') and (key in ('guide-007','overhead-026','seat-107','legacy-749') or os.environ.get('B501_ALLSHOTS')):
   stats['image_sha']=render(s,cam,key,dest/(role+'-'+key+'.png'))
  write(dest/(role+'-shots.json'),rec)
if __name__=='__main__':
 a=args(); run(a[1],a[2:],a[0]=='test')

