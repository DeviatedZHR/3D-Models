from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from core11 import *
from relief10 import adapt
import over10
def isolate(x):
 if x and x.animation_data and x.animation_data.action:x.animation_data.action=x.animation_data.action.copy()
def clone(src,k):
 sc=B.scenes.new(k);sc.world=src.world;sc.render.fps=24;sc.frame_start=0;sc.frame_end=170
 sc['trial']=k; lut={}
 for cl in src.collection.children:
  col=B.collections.new(k+' / '+cl.name.split('/')[-1]);sc.collection.children.link(col)
  for o in cl.objects:
   if o not in lut:
    ob=lut[o]=o.copy()
    isolate(ob)
    if ob.type in ['CAMERA','MESH','ARMATURE','LIGHT']:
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

  for tgt in [ob,ob.data if ob.type in ['ARMATURE','MESH','LIGHT']else None,ob.data.shape_keys if ob.type=='MESH'else None]:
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

import rig11,pin11,support11
pool=source()
activate(pool['A0'],1)
for n in ['A1','A2']:
 B.scenes.remove(pool.pop(n))
out={}
for i in (1,2,3):
 n='B'+str(i)
 sc=pool[n]=clone(pool['A3'],n)
 print('build',n,flush=True)
 sc.name=n+' · '+['直接试穿','腰胯适配','全身关节适配'][i-1]
 sc['source']='V52.10 / A0 + A3';sc['role']='候选 · 不用于运行版'
 ob=ids(sc)
 out[n]={'pin':pin11.apply(ob),'profile':rig11.init(sc,pool['A0'],i),'rest':rig11.rig(sc,pool['A0'],i)}
 if i>=2:support11.clean(ob)
 if i==3:
  rig11.warp(ob['0973'],lambda p:rig11.skin(p,'leg'))
  support11.foot(sc)
 support11.stance(sc)
 if i==3:
  out[n]['support']=support11.support(sc);support11.sleeve(sc)
 rigof(sc).animation_data.action.name=n+' / 01–109 上肢 / 110–170 姿态组合'
 activate(sc,1)
for n,sc in pool.items():
 activate(sc,1)
 if n.startswith('B'):
  rr.local['studio']=(0,0,0,0,895,1920)
  rr.camera(sc,'studio');sc.render.resolution_x=950;sc.render.resolution_y=1360
  sc.render.filepath='//Review-'+n+'-'
for tx in list(B.texts):
 if tx.name.startswith('00 · V52.10'):B.texts.remove(tx)
tx=B.texts.new('00 · V52.11 选型说明')
tx.write("""基石少女   /   V52.11
界面右上切换场景。A0、A3 保留上轮原件。B1 直接试穿，B2 腰胯适配，B3 校准肩带、脊柱和四肢。
三套试穿沿用 A0 腰线及裙长。请特别检查腰胯、肩胛、肘、过顶抬臂和坐姿。
时间轴 0 为 A 字。1 垂臂，13 平举，37 过顶，85 招手，110 A 字，120 屈肘，130 交臂，140 迈步，150 屈膝，160 坐姿，170 垂臂。
动作仅用作比较。已知服装相交和过度拉伸详见随包检测。未作正式拓扑、物理、运行端导出。勿套用旧缓存。
各场景网格、骨架和动作独立，材质共享。原角色署名 宁嗲我叫那路多。""")
activate(pool['B2'],1)
dest=P if 'final' in args else U/(args[0]+'.blend')
assert not dest.exists(),dest
rr.dump(D/'Audit/build.json' if dest==P else dest.with_suffix('.json'),out)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('OK',dest,flush=True)
