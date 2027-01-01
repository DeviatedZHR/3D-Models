from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from core12 import *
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

import finish12
pool=source()
src=pool['B3'];activate(src,0)
for k,s in pool.items():
 if k!='B3':B.scenes.remove(s)
sc=clone(src,'T1');ob=ids(sc)
sc.name='T1 · 全身拓扑重建';sc['source']='V52.11-B3';sc['role']='制作母版 · M · 动作检查'
out={}
def run(mod):
 activate(sc,0)
 print('stage',mod,flush=True)
 out[mod]=__import__(mod).apply(sc,ob)
 activate(sc,0)
if 'test' in args:out['finish']=finish12.apply(sc,ob,False)
else:
 for k in ('sleeve12','body12','skirt12','finish12'):run(k)
 import body12
 activate(sc,0)
 out['palm']=body12.palm(sc,ob)
 for k in ('relief12','middle12','tension12'):run(k)
for s in (src,sc):activate(s,1)
sc.render.filepath='//Review-T1-'
rr.local['studio']=(0,0,0,0,895,1920)
rr.camera(sc,'studio');sc.render.resolution_x=950;sc.render.resolution_y=1360
for tx in list(B.texts):
 if tx.name.startswith('00 · V52.11'):B.texts.remove(tx)
tx=B.texts.new('00 · V52.12 制作说明')
tx.write("""基石少女    /    V52.12    /    B3 → T1
右上角切换场景。B3 是 V52.11 的确认版，T1 是重建版。两个场景的骨架、网格和动作独立，材质共享。
时间轴 0 为 A 字。1 垂臂，13 平举，37 过顶，85 招手，110 A 字，120 屈肘，130 交臂，140 迈步，150 屈膝，160 坐姿，170 垂臂。
重点检查侧腰、腋下、袖根、后裙折边和手与裙侧的接触。形态键和几何节点参与变形，测试动作不包含动力学。
模型、接缝和检查结果见工程记录。旧版物理和运行端缓存不可套用。原角色署名 宁嗲我叫那路多。""")
activate(sc,1)
dest=P if 'final' in args else U/(args[0]+'.blend')
assert not dest.exists(),dest
rr.dump(D/'Audit/build.json' if dest==P else dest.with_suffix('.json'),out)
# Shared shader controls belonged to an earlier starter scene. Keep an explicit
# local empty to drive shared surfaces, even if the starter scene is removed.
ctrl=B.objects.new('V52.12 · 材质光照',None)
sc.collection.objects.link(ctrl);ctrl.empty_display_size=.035
ctrl['VioletSky']=0.;ctrl['StudioBacklight']=1.
for ma in B.materials:
 nt=ma.node_tree
 if not nt or not nt.animation_data:continue
 for dr in nt.animation_data.drivers:
  for var in dr.driver.variables:
   for t in var.targets:
    if t.data_path in ('["StudioBacklight"]','["VioletSky"]'):t.id=ctrl
activate(sc,0);activate(sc,1)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
with dest.open('r+b') as fd:
 import os;os.fsync(fd.fileno())
print('OK',dest,flush=True)
