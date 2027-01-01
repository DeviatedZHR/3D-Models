from pathlib import Path
from mathutils import Vector
import bpy,sys,json,hashlib,numpy as np,runpy
v=Path(__file__).resolve().parent
src=v.parent/'v34/master.blend'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert H(src)==json.loads((src.parent/'preservation.json').read_text('utf8'))['V34']['sha256']
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
assert s.name.startswith('01 · V34')
log={'source':H(src)}
s.name='01 · V35 基石少女 · 标准 A 站姿'
for x in ('hair','cloth'):
 if x=='cloth' and 'nocloth' in sys.argv:continue
 log[x]=runpy.run_path(str(v/x/'apply.py'))['apply'](s)
 print(x,str(log[x])[:440],flush=True)
s.frame_set(s.frame_current);bpy.context.view_layer.update()
log['seams']=runpy.run_path(str(v/'seam.py'))['apply'](s)
layer=runpy.run_path(str(v/'layer.py'));log['layer']=layer['apply'](s);log['fit']=layer['qa'](s)
q=log['fit'];assert not q['self_pairs']+q['skin_pairs']+q['nonmanifold_edges']+sum(q['cloth_pairs'].values())
assert q['coverage_total']==q['coverage_hits']
# Use small changes to the existing tangent lobes; preserve the opacity branches and masks.
group=bpy.data.node_groups['34 · 银发｜分束、丝光与透边']
def label(x):return next(y for y in group.nodes if y.label==x)
label('分缝衰减').inputs[1].default_value=.51
label('沿发流分束').inputs[1].default_value=(.695,.708,.801,1.)
label('银丝窄瓣').inputs[1].default_value=125.
s['V35']='标准站姿定稿 · 在 13 · Studio 自定义属性中控制主光与逆光。'
notes=bpy.data.texts.new('00 · V35 站姿定稿与编辑说明');notes.use_fake_user=True;notes.use_module=False
notes.write("""基石少女    /    V35    静态 A 站姿
本地个人学习研究用，原 PMX 《白毛少女》作者宁嗲我叫那路多。请保留原作者限制，不得转载、商用或训练模型。
本轮在 V34 材质版基础上调整场景 01。原有面部、上眼眶、表情与骨架保留。场景 02 至 06 仍为旧的动作参考。
银发主体新增形态键 35 · 侧发弧面与颊侧收尖，1 为本版形状。0 可用于观察之前的侧发几何，分束属性仍使用当前版。
在大纲视图中查找 35 · 安全裤 可选中独立的靛蓝贴身内层。采用现有髋腿骨骼，保留实时厚度修改器。不要单独移动衣物。
材质与主光控制沿用 V34。选择 13 · Studio 在对象自定义属性中设置 KeyX34、KeyY34、KeyZ34 和 StudioBacklight。
Cycles 配合 Standard。当前脸部投影基于标准姿态空间，转动相机即可观察。后续头部转动时应改为头部局部空间。
仅静态站姿做过服装接触检查。装配接触、主发内部重叠和极限动作的碰撞仍须分别处理。
""")
s.render.filepath='//render/V35_'
bpy.context.preferences.filepaths.save_version=0
s.frame_set(s.frame_current);bpy.context.view_layer.update()
for o in bpy.context.selected_objects:o.select_set(False)
target=v/('master.blend' if 'final' in sys.argv else 'draft.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
log['sha256']=H(target)
(v/('changes.json' if 'final' in sys.argv else 'trial.json')).write_text(json.dumps(log,ensure_ascii=False,indent=1,default=lambda o:o.item() if isinstance(o,np.generic) else str(o)),'utf8')
print('OK',target.name,log['sha256'])
