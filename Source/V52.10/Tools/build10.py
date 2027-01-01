from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from core10 import *
from relief10 import adapt
import over10
def isolate(x):
 if x and x.animation_data and x.animation_data.action:x.animation_data.action=x.animation_data.action.copy()
def clone(src,k):
 sc=B.scenes.new(k);sc.world=src.world;sc.render.fps=24;sc.frame_start=1;sc.frame_end=109
 sc['trial']=k; lut={}
 for cl in src.collection.children:
  col=B.collections.new(k+' / '+cl.name.split('/')[-1]);sc.collection.children.link(col)
  for o in cl.objects:
   if o not in lut:
    ob=lut[o]=o.copy()
    isolate(ob)
    if ob.type in ['CAMERA','MESH','ARMATURE']:
     ob.data=o.data.copy();isolate(ob.data)
    if ob.type=='MESH':
     ob.name=k+' / '+tag(o);isolate(ob.data.shape_keys)
    if ob.type=='ARMATURE':ob.name=k+' / Keystone'
    if ob.type=='CAMERA':sc.camera=ob
   col.objects.link(lut[o])
 assert len(lut)==len(src.objects)
 for o,ob in lut.items():
  if o.parent in lut:ob.parent=lut[o.parent]
  for mod in ob.modifiers:
   if hasattr(mod,'object')and mod.object in lut:mod.object=lut[mod.object]
   if mod.type!='NODES' or not mod.node_group:continue
   mod.node_group=mod.node_group.copy()
   for nd in mod.node_group.nodes:
    for pin in nd.inputs:
     if pin.type=='OBJECT' and pin.default_value in lut:pin.default_value=lut[pin.default_value]

  for tgt in [ob,ob.data if ob.type in ['ARMATURE','MESH']else None,ob.data.shape_keys if ob.type=='MESH'else None]:
   if not tgt or not tgt.animation_data:continue
   for dr in tgt.animation_data.drivers:
    for va in dr.driver.variables:
     for ta in va.targets:
      if ta.id in lut:ta.id=lut[ta.id]
  for item in [ob]+(list(ob.pose.bones)if ob.type=='ARMATURE' else []):
   for c in item.constraints:
    if hasattr(c,'target')and c.target in lut:c.target=lut[c.target]
 for m in src.timeline_markers:sc.timeline_markers.new(m.name,frame=m.frame)
 activate(sc,0)
 return sc
base=source();base['trial']='A0'
for im in B.images:
 if im.source=='FILE':im.use_fake_user=True
for s in list(B.scenes):
 if s!=base:B.scenes.remove(s)
pool={'A0':base};out={}
activate(base,0)
for k in [1,2,3]:
 label='A'+str(k);print('create',label,flush=True)
 sc=clone(base,label);pool[label]=sc
 objs=ids(sc)
 out[label]={'pin':pin10.apply(objs),'morph':morph10.deform(sc,rigof(sc),objs,k)}
for k,(name,sc) in enumerate(pool.items()):
 sc.name=name+' · '+['V52.9 E2 对照','保形校准','折中比例','参考骨段'][k]
 sc['source']='V52.9 E2';activate(sc,1)
 for ob in sc.objects:
  if ob.name.startswith('37 · 表情与视线') and ob.animation_data:
   for dr in ob.animation_data.drivers:
    if 'HeadLight' in dr.data_path:
     for v in dr.driver.variables:
      for t1 in v.targets:
       if t1.id_type=='OBJECT':t1.id=next(a for a in sc.objects if a.name.startswith('37 · 头部光照基准' if v.name in ('u','v','w')else '主光 · 天光'))
 st=next(o for o in sc.objects if 'StudioBacklight'in o)
 for lt in sc.objects:
  if lt.type!='LIGHT':continue
  lt.data=lt.data.copy();isolate(lt.data)
  for item in [lt,lt.data]:
   if not item.animation_data:continue
   for fc in item.animation_data.drivers:
    for var in fc.driver.variables:
     for tg in var.targets:
      if tg.id_type=='OBJECT' and any(a in tg.data_path for a in ('KeyX34','KeyY34','KeyZ34','StudioBacklight')):tg.id=st
 if k:
  adapt(sc,k,[.35,1.45,3.25]);over10.adapt(sc,k,[8,14,18],[0,0,0])
 out.setdefault(name,{})['poses']=poses10.add(sc)
 rigof(sc).animation_data.action.name=name+' / 01–109 举臂 / 110–170 关节检查'
 rr.local['studio']=(0,0,0,0,895,1920)
 rr.camera(sc,'studio');sc.render.resolution_x=950;sc.render.resolution_y=1360
 sc.render.filepath='//Review-'+name+'-'
 sequence(sc,U/('seq'+name+'.npz'))
 print('ready',name,flush=True)
activate(pool['A2'],1)
for tx in list(B.texts):
 if tx.name.startswith('00 · V52.9'):B.texts.remove(tx)
tx=B.texts.new('00 · V52.10 选型指南')
tx.write("""基石少女   /   V52.10    人体与骨架试配
A0 保留 V52.9 E2 的几何及原动作，新增同一组姿态检查。
A1 保持原体态与总臂长，局部顺滑、前移肘关节分段。A2 取中间值。A3 向参考主要骨长接近。
A1–3 采用同款修正胸扣。人体及衣物拓扑不变。A2 为预览，尚未确认。
场景选择置于窗口右上方。时间轴 0 是 A 字，1 垂臂，13 平举，25 斜举，37 过顶，85 单手。
110 A字，120 屈肘，130 交臂，140 迈步，150 屈膝，160 坐姿，170 回落。
新增姿态供逐帧几何测试，未求解服装物理，存在穿插。不要用于运行版导出或复用此前的碰撞缓存。
场景各自拥有独立网格、骨架、关键帧，共享材质。角色原型 · 宁嗲我叫那路多。
""")
# Preserve shared stage control at the original numeric defaults.
studio=next(o for o in base.objects if 'StudioBacklight'in o)
if 'VioletSky'not in studio:studio['VioletSky']=0.0
for m in B.materials:
 nt=m.node_tree
 if not nt or not nt.animation_data:continue
 for fc in nt.animation_data.drivers:
  dr=fc.driver
  for v in dr.variables:
   for tgt in v.targets:
    if tgt.id_type=='OBJECT' and tgt.data_path in ('["VioletSky"]','["StudioBacklight"]'):tgt.id=studio
  if dr.type!='SCRIPTED':continue
  try:
   val=float(dr.expression)
   cur=nt.path_resolve(fc.data_path)
   if not isinstance(cur,(int,float)):cur=cur[fc.array_index]
   if abs(cur-val)>1.e-6:continue
  except Exception:continue
  for v in list(dr.variables):
   if any(t.id is None or t.data_path in ('["VioletSky"]','["StudioBacklight"]') for t in v.targets):dr.variables.remove(v)
dest=P if 'final'in args else U/(args[0]+'.blend')
assert not dest.exists()
rr.dump(D/'Audit/build.json'if dest==P else dest.with_suffix('.json'),out)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('saved',dest,dest.stat().st_size,flush=True)
