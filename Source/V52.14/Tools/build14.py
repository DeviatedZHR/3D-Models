from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from core14 import *
from relief10 import adapt
import over10
def isolate(x):
 if x and x.animation_data and x.animation_data.action:x.animation_data.action=x.animation_data.action.copy()
def clone(src,k):
 sc=B.scenes.new(k);sc.world=src.world;sc.render.fps=24;sc.frame_start=0;sc.frame_end=171
 sc['trial']=k; lut={}
 for cl in src.collection.children:
  col=B.collections.new(k+' / '+cl.name.split('/')[-1].strip());sc.collection.children.link(col)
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


pool=source();src=pool['U1'];activate(src,171)
for k,s in pool.items():
 if k!='U1':B.scenes.remove(s)
src['trial']='A0';src.name='A0 · V52.13 原版'
out={}
def sample(k):
 sc=clone(src,k);sc.name=k+' · '+{'A1':'原型顺袖','A2':'参考重裁','A3':'管理员衣片试装'}[k]
 sc['source']='V52.13-U1';ob=ids(sc);row={}
 if 'testhead'not in args:
  import body14
  row['body']=body14.apply(sc,ob,k);activate(sc,0)
  if k=='A3':
   import coat14
   row['coat']=coat14.apply(sc,ob)
  else:
   import sleeve14
   row['sleeve']=sleeve14.apply(sc,ob,k)
 import head14
 row['head']=head14.apply(sc,ids(sc))
 out[k]=row;return sc
select=['A2'] if 'testhead'in args else ['A1','A2','A3']
for k in select:
 print('BUILD',k,flush=True);sample(k)
if 'testhead'in args:sys.exit(0)
dest=P if 'final'in args else U/(args[0]+'.blend')
assert not dest.exists(),dest
from mathutils import Quaternion
for sc in B.scenes:
 activate(sc,171)
 sc.use_preview_range=False
 sc.frame_preview_start=1;sc.frame_preview_end=170;sc.use_preview_range=False
 sc['阅览指引']='F1 标准站姿 | F1–170 测试 | F171 垂臂 | A1–3 的 F172–174 为头肩比例测试'
 sc.timeline_markers.new('垂臂 · 头部原比例',frame=171)
activate(next(s for s in B.scenes if s['trial']=='A2'),171)
for scr in B.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;rv=sp.region_3d
   rv.view_rotation=Quaternion((.70710678,.70710678,0,0));rv.view_location=(0,0,.92);rv.view_distance=2.15;rv.view_perspective='ORTHO'
   sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False;sp.show_region_ui=False
help=B.texts.new('00 · V52.14 阅览说明.txt')
help.write('基石少女  /  V52.14\n\n顶部场景选择 A0 原版、A1 原型顺袖、A2 参考重裁、A3 女管理员袖片试装。\nF1 至 F170 为动作测试，F171 自然垂臂。\nA1 至 A3 另有 F172–174，依次是头部上移、上移并缩放至 98%、96%。头部选项只供静态比较。\n小键盘 1 正面，3 侧面，Ctrl 1 背面。切换材质预览可查看贴图。\n各场景独立网格和骨架，部分材质共享，编辑材质前请先复制。\n')
(D/'Audit'/'build.json' if dest==P else U/'draftbuild.json').write_text(json.dumps(out,ensure_ascii=False,default=lambda x:x.tolist()if hasattr(x,'tolist')else str(x)),encoding='utf8')
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
with dest.open('r+b') as fd:
 import os
 os.fsync(fd.fileno())
print(dest,dest.stat().st_size,flush=True)

