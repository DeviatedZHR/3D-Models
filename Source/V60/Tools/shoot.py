"""Cycles. Two cameras on the same clock. Run either view or both, with concurrent workers."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
meta=json.loads(((root/'V59/Audit/build-U1.json' if mode=='base' else base/'Audit'/('build-'+tag+'.json'))).read_bytes())
assert meta['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
if mode=='base' and 'original' not in args:
 exec(tool('mesh'));exec(tool('materials60'));install_materials60()
for marker in s.timeline_markers:marker.camera=None
s.camera=bpy.data.objects['Q1 · 动态实测'];s.frame_set(354);update()
exec(tool('render'))
cam.parent=None
exec(tool('studio'))
controller=next(o for o in s.objects if o.name.startswith('13 · Studio'))
sun=Vector((-.19,-.80,.6)).normalized()
for k,u in zip('XYZ',sun):controller['Key'+k+'34']=u
controller.update_tag();update()
exec(tool('projection'))
exec(tool('camera'))
scanF=base/'Audit'/meta.get('camera_anchor','scan-'+tag+'.json')
if 'camera_anchor_sha' in meta: assert hashlib.sha256(scanF.read_bytes()).hexdigest()==meta['camera_anchor_sha']
scan=json.loads(scanF.read_bytes())
paths=prepare(meta,scan)
if 'cpu' not in args:
 assert any(t.type=='CUDA' and t.use for t in pref.devices)
 c.denoiser='OPTIX' if 'optix' in args else 'OPENIMAGEDENOISE';c.denoising_use_gpu=True
if 'faster' in args:c.max_bounces=2
if 'run' in args:
 assert scan is not None
 print('scan',scanF,flush=True)
r.image_settings.compression=12
viewlist=('full','face')if 'both'in args else (args[3],)
frames=list(range(len(meta['notes'])))
if 'rev'in args:frames.reverse()
if 'pick'in args:frames=list(map(int,args[args.index('pick')+1:]))
folder=base/'Temp'/args[4];folder.mkdir(exist_ok=True)
ss=int(args[5]);s.cycles.samples=ss
for i in frames:
 if all((folder/(view+str(i).zfill(4)+'.json')).exists() for view in viewlist):continue
 s.frame_set(first+i);update();update_footlights()
 for view in viewlist:
  name=view+str(i).zfill(4)
  dest=folder/(name+'.png');record=folder/(name+'.json');lock=folder/(name+'.lock')
  if dest.exists() and record.exists():continue
  try:lock.touch(exist_ok=False)
  except FileExistsError:continue
  try:
   place(cam,i,view)
   r.resolution_x=9*detail;r.resolution_y=12*detail
   r.filepath=str(dest)
   update()
   pose=[list(cam.location),list(cam.rotation_quaternion),cam.data.lens]
   bpy.ops.render.render(write_still=True,scene=s.name)
   info=dict(i=i,frame=first+i,name=name,camera=pose,source=meta['sha256'],samples=ss,device=c.device,quality=detail,sha=hashlib.sha256(dest.read_bytes()).hexdigest())
   record.write_text(json.dumps(info),'utf8')
  finally:lock.unlink(missing_ok=True)
