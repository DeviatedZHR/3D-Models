"""Compare all rendered meshes, final transforms, cloth, face, and camera paths."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
m=json.loads((base/'Audit'/('build-'+tag+'.json')).read_bytes())
assert m['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
obs=sorted([o for o in s.objects if o.type=='MESH'and not o.hide_render],key=lambda x:x.name)
rows={}
combined='extra' in m
test='extra' in args
if combined:
 sc={}
 for j in [1,2,0]:
  exec(bpy.data.texts['W3 · 切换预览.py'].as_string(),sc)
  assert s['V61_view']==j
  assert s.camera.name==[m['cameras']['full'],m['cameras']['face'],m['extra']['cameras']['full']][j]
  assert s.frame_preview_start==[4900,4900,5400][j] and s.frame_preview_end==[5235,5235,5651][j]
 if test:sc['view61'](2)
if test and not combined:s.render.resolution_x=840
cameras=m['extra']['cameras'] if combined and test else m['cameras']
for f in (range(5400,5652) if test else range(4900,5236)):
 sample(f);h=hashlib.sha256()
 for o in obs:
  ob=evaluate(o);me=ob.data
  h.update(o.name.encode());h.update(np.asarray(ob.matrix_world,'f').tobytes())
  v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);h.update(v)
  if f in (4900,5235,5400,5651):
   t=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',t);h.update(t)
 for name in cameras.values():
  cam=evaluate(bpy.data.objects[name])
  h.update(np.array(cam.matrix_world,'f').tobytes());h.update(np.array([cam.data.lens],'f').tobytes())
 rows[str(f)]=h.hexdigest()
 if f%60==0:print(f,len(obs),flush=True)
(base/'Audit'/('match-'+tag+('-extra' if test else '')+'.json')).write_text(json.dumps(dict(source=m['sha256'],n=len(obs),frames=rows),indent=1),'utf8')
if test and combined:
 other=json.loads((base/'Audit/match-DW3-extra.json').read_bytes())
 assert other['frames']==rows and other['n']==len(obs)
elif tag!='W1' and not test:
 x=json.loads((base/'Audit/match-W1.json').read_bytes());a=json.loads((base/'Audit/build-W1.json').read_bytes())
 assert x['frames']==rows and x['n']==len(obs)
 assert all(m['tools'][k]==a['tools'][k] for k in ('move61','silk61','camera61'))
 assert all(m[k]==a[k]for k in ('paths','cameras','performance','silk','response'))
