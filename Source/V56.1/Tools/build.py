from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode in ('test','create')
for module in ('mesh','stance','takes','xpbd','rig_physics'):exec(tool(module))
out=base/('Blender' if mode=='create' else 'Temp')/('基石少女-V56.1-'+tag+'.blend')
assert not out.exists()
sample(354)
order,clips=perform(args[3:],{'arrival':('upper',102,158,'左')})
meta=dict(source=hashlib.sha256(path.read_bytes()).hexdigest(),order=order)
meta['sim']=physics(order,clips);print(order,flush=True)
for i,name in [(1,'cuff'),(2,'seam'),(4,'guard'),(8,'overlap')]:
 if detail&i:
  namespace={'__name__':name,'__file__':str(base/'Tools'/(name+'.py'))}
  sample(354)
  exec(tool(name),namespace)
  meta[name]=namespace['install_'+name](s)
  print(name,meta[name],flush=True)
if detail==15:
 sample(354);exec(tool('charm'));meta['charm']=install_charm(s)
if mode=='create':exec(tool('finish'))
sample(first)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
meta['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(base/'Audit'/('build-'+tag+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
print('written',out,flush=True)
