from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from core13 import *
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
 assert set(src.objects)-set(lut)==set(src.collection.objects)
 for o,ob in lut.items():
  if o.parent in lut:ob.parent=lut[o.parent]
  for mod in ob.modifiers:
   if hasattr(mod,'object')and mod.object in lut:mod.object=lut[mod.object]
   if mod.type!='NODES' or not mod.node_group:continue
   mod.node_group=mod.node_group.copy()
   ad=mod.node_group.animation_data
   if ad:
    for drv in ad.drivers:
     for var in drv.driver.variables:
      for ta in var.targets:
       if ta.id in lut:ta.id=lut[ta.id]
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

pool=source()
src=pool['T1'];activate(src,0)
for k,s in pool.items():
 if k!='T1':B.scenes.remove(s)
sc=clone(src,'U1');ob=ids(sc)
sc.name='U1 · 肩袖与衣层精修';sc['source']='V52.12-T1';sc['role']='制作母版 · M · 复核'
out={}
def run(mod):
 activate(sc,0)
 print('stage',mod,flush=True)
 out[mod]=__import__(mod).apply(sc,ob)
 activate(sc,0)
for k in (args[1:] if 'final'not in args else ['coat13','arm13','sleeve13','collar13','dress13','trim13']):run(k)
import arm13
out['display']=arm13.display(sc)
import cuff13
out['cuff13']=cuff13.apply(sc,ob)
for k in ['collar13extra','sleeve13extra','arm13stretch']:run(k)
activate(src,1);activate(sc,171)
sc.render.filepath='//Review-U1-'
rr.local['studio']=(0,0,0,0,895,1920)
rr.camera(sc,'studio');sc.render.resolution_x=950;sc.render.resolution_y=1360
for tx in list(B.texts):
 if tx.name.startswith('00 · V52.12'):B.texts.remove(tx)
tx=B.texts.new('00 · V52.13 制作说明')
tx.write("""基石少女    /    V52.13    /    T1 → U1
场景 T1 是 V52.12 原始对照，U1 为本次肩袖与衣层精修。两场景的骨架、网格和动作独立，材质与光照控制共享。
F171 为新增自然垂臂展示。F0–170 为保留的同动作试验，播放循环建议设为 1–170。
F0 A 字，1 垂臂，13 平举，37 过顶，85 招手，110 A 字，120 屈肘，130 交臂，140 迈步，150 屈膝，160 坐姿，170 垂臂。
重点检查上臂外轮廓、袖肘、翻领、腰裙受力与手掌避让。未运行物理解算。原角色署名 宁嗲我叫那路多。""")
dest=P if 'final' in args else U/(args[0]+'.blend')
assert not dest.exists(),dest
rr.dump(D/'Audit/build.json' if dest==P else dest.with_suffix('.json'),out)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
with dest.open('r+b') as fd:
 import os;os.fsync(fd.fileno())
print('OK',dest,flush=True)
