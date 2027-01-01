from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
if mode=='base':
 if 'plain' not in args:exec(tool('silk61'));install_silk61()
 meta=json.loads((root/'V60/Audit/build-V2.json').read_bytes())
else:
 meta=json.loads((base/('Audit/build-'+tag+'.json')).read_bytes())
assert meta['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
for marker in s.timeline_markers:marker.camera=None
s.camera=bpy.data.objects['Q1 · 动态实测'];sample(354)
exec(tool('render'));cam.parent=None;exec(tool('studio'))
controller=next(o for o in s.objects if o.name.startswith('13 · Studio'))
sun=Vector((-.19,-.80,.6)).normalized()
for k,u in zip('XYZ',sun):controller['Key'+k+'34']=u
controller.update_tag();update()
if 'cpu' not in args:
 assert any(t.type=='CUDA' and t.use for t in pref.devices);c.denoising_use_gpu=True
r.image_settings.compression=12
r.resolution_x=9*detail;r.resolution_y=12*detail
folder=base/'Temp'/args[4];folder.mkdir(exist_ok=True)
ss=int(args[5]);s.cycles.samples=ss
s.use_preview_range=False
views=('full','face') if args[3]=='both' else (args[3],)
def shot(view):
 s.camera=bpy.data.objects[meta['cameras'][view]]
 return s.camera
if 'pick' in args:
 for f in map(int,args[args.index('pick')+1:]):
  if tag.startswith('DW'):r.resolution_x=int(10.5*detail)
  sample(f);update_footlights()
  for view in views:
   cam=shot(view);update()
   r.filepath=str(folder/(view+str(f)+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
