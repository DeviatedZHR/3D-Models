from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from core16 import *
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



pool=source();src=pool['B3'];activate(src,171)
for k,s in pool.items():
 if k!='B3':B.scenes.remove(s)
src['trial']='C0';src.name='C0 · B3 + H2 对照'
out={'C0':{'base':'V52.15 / B3 H2'}}
activate(src,0)
for k in keys[1:]:
 print('BUILD',k,flush=True);sc=clone(src,k);sc.name=k+' · '+{'C1':'袖根与安装','C2':'抬肩收宽','C3':'抬肩合领'}[k]
 sc['source']='V52.15-B3';ob=ids(sc);row={}
 if 'dynamic' in args or 'final' in args:
  import relieve16
  row['relief']=relieve16.apply(sc,ob);activate(sc,0)
  import tension16
  row['tension']=tension16.apply(sc,ob);activate(sc,0)
 if 'mount' in args or 'final' in args:
  import mount16
  row['mount']=mount16.apply(sc,ob);activate(sc,0)
  if 'final' in args or 'left' in args:row['left']=mount16.apply_left(sc,ob);activate(sc,0)
  import mountcurve
  row['hook']=mountcurve.return_hook(sc,ob);activate(sc,0)
 import cut16
 row['fit']=cut16.apply(sc,ob,k);activate(sc,0)
 out[k]=row
dest=P if 'final'in args else U/(args[0]+'.blend')
assert not dest.exists(),dest
from mathutils import Quaternion
for sc in B.scenes:
 sc.frame_end=174
 activate(sc,171)
 sc.use_preview_range=False
 sc.frame_preview_start=1;sc.frame_preview_end=170;sc.use_preview_range=False
 sc['阅览指引']='F1–170 动作 | F171 自然垂臂 H2 | F173 H2 | F174 H3'
 for mark in sc.timeline_markers:
  if mark.frame==171:mark.name='自然垂臂 · H2'
  if mark.frame==172:mark.name='H1 · 上移'
  if mark.frame==173:mark.name='H2 · 98%'
  if mark.frame==174:mark.name='H3 · 96%'
 sc.render.engine='BLENDER_EEVEE'
 if hasattr(sc,'eevee'):sc.eevee.taa_samples=32
 sc.render.filepath='//render/'
activate(next(s for s in B.scenes if s['trial']=='C3'),171)
for scr in B.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;rv=sp.region_3d
   rv.view_rotation=Quaternion((.70710678,.70710678,0,0));rv.view_location=(0,0,.905);rv.view_distance=2.45;rv.view_perspective='ORTHO'
   sp.shading.type='MATERIAL';sp.overlay.show_overlays=False;sp.show_region_ui=False
for tb in list(B.texts):
 if '阅览说明' in tb.name:B.texts.remove(tb)
help=B.texts.new('00 · V52.16 阅览说明.txt')
help.write('基石少女  /  V52.16  肩领、袖身和动态形变\n\n场景 C0 至 C3。F1–170 测试动作均使用 H2。F171 垂臂，F173 H2，F174 H3。\n材质预览可查看虹膜与颏缘。通过配套预览启动时，切换灰模会自动隐藏轮廓层。\n场景间材质共享，单独编辑时先复制材质。')
(D/'Audit'/'build.json' if dest==P else U/'draftbuild.json').write_text(json.dumps(out,ensure_ascii=False,default=lambda x:x.tolist()if hasattr(x,'tolist')else str(x)),encoding='utf8')
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
with dest.open('r+b') as fd:
 import os
 os.fsync(fd.fileno())
print(dest,dest.stat().st_size,flush=True)
