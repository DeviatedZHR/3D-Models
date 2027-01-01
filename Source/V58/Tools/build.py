"""Append a fresh action set to S1. Leave every original track in place."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode in ('test','create')
for module in ('mesh','stance','sitting','takes','xpbd','rig_physics'):exec(tool(module))
out=base/('Blender' if mode=='create' else 'Temp')/('基石少女-V58-'+tag+'.blend')
assert not out.exists()
sample(354)
order,clips=perform(args[3:])
meta=dict(source=hashlib.sha256(path.read_bytes()).hexdigest(),order=order,files={k:hashlib.sha256((base/'Tools'/(k+'.npz')).read_bytes()).hexdigest()for k in args[3:]})
meta['sim']=physics(order,clips);print(order,flush=True)
sample(354)
if detail:exec(tool('guards'))
if mode=='create':exec(tool('finish'))
sample(first)
if mode=='test':
 (base/'Audit'/('trial-'+tag+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
 text=tool('check56').replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass')
 sys.argv=['probe','--',str(path),tag,str(first),str(order[-1]['end']),'1']+[str(q['start']) for q in order]
 ns={'__file__':str(base/'Tools/check56.py'),'__name__':'trial'}
 exec(text,ns)
else:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
 meta['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
 (base/'Audit'/('build-'+tag+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
 print('written',out,flush=True)
