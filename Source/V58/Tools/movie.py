"""Render individual camera frames using Blender Cycles. Each worker reserves a different frame."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode=='read'
s.frame_set(first);update()
exec(tool('render'));s.frame_set(354);update();exec(tool('studio'))
cam.parent=None;exec(tool('camera'))
r.image_settings.compression=14
folder=base/'Temp/film';folder.mkdir(exist_ok=True)
import os
geometry=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
obs=[obj(k)for k in ('0938','0939','0940','0941','0942','0943','0972','0010','0538','0539','0937','0962','0964')]+[geometry]
obs += [o for o in s.objects if o.type=='MESH' and o not in obs and any(m.name.startswith('Q1 · 步幅') for m in o.modifiers)]
def signature():
 dg=bpy.context.evaluated_depsgraph_get()
 h=hashlib.sha256()
 for ob in obs:
  o=ob.evaluated_get(dg);v=np.empty((len(o.data.vertices),3),'f')
  o.data.vertices.foreach_get('co',v.ravel());h.update(v);h.update(np.array(o.matrix_world,'f').tobytes())
 return h.hexdigest()
verify='verify' in args
frames=list(range(first,s.frame_preview_end+1))+list(range(4279,4322))
if 'reverse' in args:frames.reverse()
if 'some' in args:frames=list(map(int,args[args.index('some')+1:]))
if 'gpu' in args and not any(t.use and t.type=='CUDA'for t in pref.devices):raise RuntimeError('no GPU')
records={};source=hashlib.sha256(path.read_bytes()).hexdigest()
for f in frames:
 key=str(f)
 target=folder/(key+'.png')
 info=folder/(key+'.json')
 lock=folder/(key+'.lock')
 if not verify:
  if target.exists() and info.exists():continue
  try:lock.touch(exist_ok=False)
  except FileExistsError:continue
 try:
  s.frame_set(f);update()
  angle,scale,center,el=frame(f)
  geo=signature()
  if verify:
   records[key]=geo
   if f%32==0:print('frame',f,flush=True)
  else:
   update_footlights()
   shoot(key,angle,scale,center,9*detail,12*detail,el,5,'Temp/film')
   info.write_text(json.dumps(dict(source=source,frame=f,camera=[angle,scale,center,el],geometry=geo,file=hashlib.sha256(target.read_bytes()).hexdigest(),size=detail,processor=c.device)),encoding='utf8')
 finally:
  if not verify:lock.unlink(missing_ok=True)
if verify:
 (base/'Audit/film-geometry.json').write_text(json.dumps(dict(source=source,objects=[o.name for o in obs],frames=records),indent=1,ensure_ascii=False),'utf8')
