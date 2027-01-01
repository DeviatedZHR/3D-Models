import bpy,json,hashlib,sys,runpy,math
from pathlib import Path
from mathutils import Vector
v=Path(__file__).resolve().parent
src=v.parent/'shared/v33/master.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()==json.loads((src.parent/'preservation.json').read_text('utf8'))['V33']['sha256']
final='final' in sys.argv
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'))
bpy.context.window.scene=s
s.name='01 · V34 基石少女 · 标准 A 站姿'
light=s.objects['13 · Studio'];sun=s.objects['主光 · 天光']
D=sun.matrix_world.to_quaternion()@Vector((0,0,1))
for k,x in zip('XYZ',D):
 prop='Key'+k+'34';light[prop]=float(x)
 light.id_properties_ui(prop).update(min=-1.,max=1.,soft_min=-1.,soft_max=1.,default=float(x),description='指向主光的世界方向分量 · '+k)
def drive(obj,path,idx,props,expr):
 fc=obj.driver_add(path,idx) if idx!=None else obj.driver_add(path)
 d=fc.driver;d.type='SCRIPTED'
 for key,name in props.items():
  a=d.variables.new();a.name=key;a.type='SINGLE_PROP';a.targets[0].id=light;a.targets[0].data_path='["'+name+'"]'
 d.expression=expr
 return fc
xyz=dict(zip('xyz',['KeyX34','KeyY34','KeyZ34']))
sun.rotation_euler[1]=0
drive(sun,'rotation_euler',0,xyz,'atan2(sqrt(x*x+y*y),z)')
drive(sun,'rotation_euler',2,xyz,'atan2(x,-y)')
g=bpy.data.node_groups.new('34 · 光照方向','ShaderNodeTree')
for name,t in [('主光向量','Vector'),('轮廓光','Float')]:g.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocket'+t)
def nd(name,x,y,label):
 n=g.nodes.new(name);n.label=label;n.location=(x,y);return n
a=nd('ShaderNodeCombineXYZ',0,0,'主光 · 与天光控制器联动')
for i,k in enumerate(xyz):drive(a.inputs[i],'default_value',None,{k:xyz[k]},k)
n=nd('ShaderNodeVectorMath',230,0,'单位方向');n.operation='NORMALIZE'
r=nd('ShaderNodeValue',230,-210,'StudioBacklight');drive(r.outputs[0],'default_value',None,{'rim':'StudioBacklight'},'rim')
out=nd('NodeGroupOutput',475,0,'')
for w,y in [(a.outputs[0],n.inputs[0]),(n.outputs[0],out.inputs[0]),(r.outputs[0],out.inputs[1])]:g.links.new(w,y)
log={'direction':list(D)}
for sub in ['skin','silver','fabric']:
 log[sub]=runpy.run_path(str(v/sub/'apply.py'))['apply'](s)
light.update_tag();g.update_tag();sun.update_tag();bpy.context.view_layer.update();s.frame_set(s.frame_current);bpy.context.view_layer.update()
print('LAMP',[(k,light[k])for k in xyz.values()],tuple(sun.rotation_euler),[(f.driver.expression,f.driver.is_simple_expression,f.driver.is_valid,f.is_valid,[(t.name,t.targets[0].data_path,t.targets[0].id.path_resolve(t.targets[0].data_path))for t in f.driver.variables]) for f in sun.animation_data.drivers])
print('SUN',D,sun.matrix_world.to_quaternion()@Vector((0,0,1)))
assert (D-sun.matrix_world.to_quaternion()@Vector((0,0,1))).length<.00005
s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.transparent_max_bounces=32
s.cycles.device='GPU'
s.render.resolution_percentage=100
s.render.filepath='//render/V34_'
s['V34']='以 01 场景为准。选择 13 · Studio 修改自定义属性，控制主光及逆光。'
notes=bpy.data.texts.new('00 · V34 材质与使用说明');notes.use_fake_user=True;notes.use_module=False
notes.write("""基石少女   /   V34    三渲二材质研究
个人本地学习用。原 PMX 由宁嗲我叫那路多制作，须遵守原作者条款。请勿分发、商用或用于 AI 训练。
01 是本轮标准 A 站姿。02 至 06 沿用旧版动作参考。表情、骨架、几何及贴图继承 V33。
渲染选择 Cycles、Standard。首次使用 GPU 请在偏好设置中选择本机可用的计算设备，亦可用 CPU。
在大纲视图查找 13 · Studio，在对象属性的自定义属性中编辑 KeyX34、KeyY34、KeyZ34，分别为世界坐标系的主光方向分量，负 Y 照向正脸。不要全置为 0。
默认主光 (-0.52955, -0.35873, 0.76870)，换至另一侧可试 (0.788, -0.536, 0.311)。StudioBacklight 在 0 至 1 之间调节逆光。无需自动执行脚本。
查看以 34 开头的材质和节点组。面部为标准姿态空间中的解析阴影边界，保留原网格法线。转动相机观察，不要单独旋转角色根骨。表情大幅度变化或转头时尚需绑定到头部空间。
实时预览在独立 HTML 中使用近似光照，不读取本文件。
""")
(v/('finish.json' if final else 'draft.json')).write_text(json.dumps(log,indent=1,ensure_ascii=False,default=str),'utf8')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/('master.blend' if final else 'draft.blend')),compress=True,relative_remap=False)
