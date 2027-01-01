from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode in ('test','create')
for mod in ('mesh','driver_space','takes'):exec(tool(mod))
meta={'parent_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
prop_hide()
if detail>0:meta['axes']=axes()
order,clips=perform(args[3:]);meta['order']=order
last=s.frame_end;nt=last-first+1
if detail>0:
 for n in ('xpbd','garment','guard'):
  if (base/'Tools'/(n+'.py')).exists():exec(tool(n))
if mode=='create':exec(tool('finish'))
sample(first)
out=base/('Blender' if mode=='create' else 'Temp')/('基石少女-V56-'+tag+'.blend')
assert not out.exists() and ((mode=='test')==tag.startswith('T'))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
meta['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(base/'Audit'/('build-'+tag+'.json')).write_text(json.dumps(meta,indent=1,ensure_ascii=False),'utf8')
print('saved',out,order,flush=True)
