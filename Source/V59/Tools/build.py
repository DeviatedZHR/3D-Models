"""Append one continuous performance. T1 is strictly read only."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode in ('test','create')
out=base/('Blender' if mode=='create' else 'Temp')/('基石少女-V59-'+tag+'.blend')
assert not out.exists()
for module in ('mesh','stance','acting','takes','xpbd','rig_physics'):exec(tool(module))
sample(354)
order,clips,q=perform(['approach'])
meta=dict(source=hashlib.sha256(path.read_bytes()).hexdigest(),order=order,events=q['events'],files={k:hashlib.sha256((base/'Tools'/(k+'.npz')).read_bytes()).hexdigest() for k in ['approach','upper','rig']})
meta['sim']=physics(order,clips)
print('physics',meta,flush=True)
data=clips[0]
for k in ['root','yaw','chest','pel']:meta[k]=data[k].tolist()
meta['notes']=q['notes']
if mode=='create' or 'cam' in args:exec(tool('finish'))
sample(first)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
meta['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(base/'Audit'/('build-'+tag+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
print('written',out,flush=True)
