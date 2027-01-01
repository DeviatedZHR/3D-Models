from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode in ('test','create') and tag.isalnum() and (tag.startswith('D')==(mode=='test'))
out=base/('Temp' if tag.startswith('D') else 'Blender')/('基石少女-V61-'+tag+'.blend')
assert not out.exists(),out
modules=['mesh','move61','flex61','adapt61','silk61','camera61','manual61']
scripts={k:tool(k) for k in modules+['adapt_xpbd','actions','build','base']}
for name in modules:exec(scripts[name])
meta=dict(source=hashlib.sha256(path.read_bytes()).hexdigest(),tools={k:hashlib.sha256(t.encode()).hexdigest()for k,t in scripts.items()})
meta['performance']=q=install_move61()
print('capture',q['count'],q['events'],flush=True)
meta['response']=install_adapt61(first,q['count'])
print('solved',meta['response'].keys(),flush=True)
manual=manual61(meta['response'])
compile(manual,'W1_rebake.py','exec')
block=bpy.data.texts.new('W1 · 重新解算.py');block.use_module=False;block.write(manual)
meta['manual']=hashlib.sha256(manual.encode()).hexdigest()
meta['silk']=install_silk61()
meta['cameras'],meta['paths']=camera61(q,meta['response'])
s['V61_source']=meta['source'];s['V61_take']=tag
credits=f"""基石少女 · 引路    {tag} 复核版
B1  4900–5235    24 fps    主镜头 W1 · 引路 / 全身   第二机位 W1 · 引路 / 近景
身体动作源 © 2022 Bandai Namco Research Inc. All Rights Reserved. CC BY-NC 4.0
https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset
https://creativecommons.org/licenses/by-nc/4.0/
dataset-1_guide_normal_001.bvh  镜像重定向、手势与视线重编排。保留原有片段及许可。
动画已保存在工程中。换动作后，可在 B1 设置新连续预览区间，手动运行内置的 W1 · 重新解算.py。原有动作直接播放即可，不需要启用自动执行。\n换动作不移动原摄影机，深屈髋随实测大腿角度调用现有衣料褶皱。使用原 KS 骨架及原始褶皱姿态库。
"""
bpy.data.texts.new('W1 · 引路 / 使用说明与动捕许可').write(credits)
sample(first)
bpy.context.preferences.filepaths.save_version=0
assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)=={'FINISHED'}
meta['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(base/'Audit'/('build-'+tag+'.json')).write_text(json.dumps(meta,indent=1,ensure_ascii=False,allow_nan=False),'utf8')
print(tag,'saved',out,meta['sha256'],flush=True)
