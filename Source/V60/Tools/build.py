"""Create a new independent Blender take. All production data are local to the copy."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode in ['create','test'] and tag.isalnum() and (mode=='test')==tag.startswith('D')
out=base/('Temp' if mode=='test' else 'Blender')/('基石少女-V60-'+tag+'.blend')
assert not out.exists(),out
exec(tool('mesh'))
meta=json.loads((root/'V59/Audit/build-U1.json').read_bytes())
meta['previous_source']=meta['source']
meta['source']=hashlib.sha256(path.read_bytes()).hexdigest()
assert meta['source']==meta.pop('sha256')
modes=['hair','cloth','edging','ribbon','belt','materials']
for name in modes:
 print('Installing',name,flush=True)
 exec(tool(name+'60'))
 meta[name]=globals()['install_'+name+'60']()
meta['tools']={name:hashlib.sha256(tool(name).encode()).hexdigest()for name in ['actions','base','build']+[f+'60' for f in modes]}
bpy.data.texts.new('V60 · 相逢 / '+tag).write("""基石少女　相逢　V60
B1    4350—4877    24 fps    U1 同步双机位
原表演、表情和摄像机沿用 U1。发根固定，发梢由头部运动驱动。
白裙与外衣共用四区衣摆场。后腰饰带随衣面绑定，羽脉和刃缘与腰羽共用渐弯。三条丝带的惯性在蒙皮之前生效。
请保留 U1 的原始动捕署名和非商业使用限制。变更动作时需要重新求解各层。
修改着色作用于整个 B1 场景。另存的 U1 可用于比对。
""")
s['V60_source']=meta['source'];s['V60_take']=tag
s.frame_preview_start=first;s.frame_preview_end=first+527;s.use_preview_range=True
sample(first)
bpy.context.preferences.filepaths.save_version=0
assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)=={'FINISHED'}
meta['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(base/'Audit'/('build-'+tag+'.json')).write_text(json.dumps(meta,indent=1,ensure_ascii=False,allow_nan=False),'utf8')
print(tag,'saved',out,meta['sha256'],flush=True)
