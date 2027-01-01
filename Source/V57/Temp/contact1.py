from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
meta=json.loads((base/'Audit/build-S1.json').read_bytes())
assert meta['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()=='176c08380a3867a34b90269c2522c0688c70f01361b7430041693774462a3c40'
g=next(m.node_group for m in obj('0940').modifiers if m.name.startswith('Q1 · 步幅'))
exec(tool('contact'))
meta['palm']=palm_pressure(g)
s.frame_set(2460);update()
out=base/'Temp/fold'/path.name
out.parent.mkdir(exist_ok=True)
assert not out.exists()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
meta['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(base/'Temp/fold/build-S1.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
