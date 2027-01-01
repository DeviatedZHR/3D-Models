"""Create a reference-free, shape-adjustable local copy of the V51 comparison."""
import bpy,numpy as np,math,json
from pathlib import Path
from mathutils import Matrix
d=Path(__file__).resolve().parents[1]
out=d/'Blender'/'V51-体型对照与调节.blend'
assert not out.exists()
bpy.ops.wm.open_mainfile(filepath=str(d/'Blender'/'V51-四组灰模.blend'),load_ui=True,use_scripts=False)
db=bpy.data
front,coat=list(db.scenes)
assert front.name.startswith('01') and coat.name.startswith('02')
ctx=bpy.context
g=np.load(d/'Audit'/'shapes.npz')
sc=db.scenes.new('03  ·  形态键调节    现款  ↔  A  /  B  /  C')
sc.world=front.world
sc.render.engine='CYCLES'
sc.cycles.samples=12
sc.cycles.use_denoising=True
sc.render.resolution_x=1060;sc.render.resolution_y=1368
sc.render.resolution_percentage=100
sc.render.filepath='//../Temp/形态键预览.png'
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='Standard'
sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='MILLIMETERS'
for o in front.objects:
 if o.type in {'LIGHT','CAMERA'}:
  a=o.copy();sc.collection.objects.link(a)
  if a.type=='CAMERA':
   a.data=o.data.copy();sc.camera=a;a.data.ortho_scale=1.93
root=next(o for o in front.objects if o.type=='EMPTY' and o.name.startswith('现款'))
b=None
for o in root.children:
 ob=o.copy();ob.parent=None;ob.matrix_parent_inverse=Matrix.Identity(4)
 ob.name='调节 / '+o.name[4:]
 sc.collection.objects.link(ob)
 if len(o.data.vertices)==18319:
  ob.data=o.data.copy()
  b=ob;b.name='体型调节 · 选择形态键';b.data.name='V51 体型'
  b.shape_key_add(name='现款',from_mix=False)
  for k,label in zip('ABC',['轻盈','均衡','充实']):
   sb=b.shape_key_add(name=k+' · '+label,from_mix=False)
   sb.data.foreach_set('co',g[k].ravel())
   sb.value=0
  b.active_shape_key_index=2
assert b is not None
ctx.window.scene=sc
ctx.view_layer.objects.active=b
b.select_set(True)
sc['提示']='对象数据属性 → 形态键。单款调到 1，其余保持 0。中间体型可用 B 0.7 + C 0.3。'
for scene in (front,coat):
 ctx.window.scene=scene
 m=next(o for o in scene.objects if o.name.startswith('B ') and o.type=='MESH' and len(o.data.vertices)==18319)
 ctx.view_layer.objects.active=m
ctx.window.scene=front
for a in ctx.screen.areas:
 if a.type=='PROPERTIES':
  a.spaces.active.context='DATA'
t=db.texts.get('V51 · 阅读.md')
t.write('\n场景 03 是单人量体灰模。选中身体，在对象数据属性下调节形态键。三项全 0 为现款。示例 B 0.7 + C 0.3。中间体型未验收。')
ctx.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=True,use_scripts=False)
assert len(bpy.data.scenes)==3 and not len(bpy.data.images) and not len(bpy.data.armatures) and not len(bpy.data.actions)
diag={}
for scene in list(bpy.data.scenes)[:2]:
 diag[scene.name]={}
 for item in scene.objects:
  if item.type!='MESH':continue
  assert item.name[0] in 'OABC'
  if len(item.data.vertices)==18319:
   q=np.array([v.co[:] for v in item.data.vertices]);err=np.abs(q-g[item.name[0]]).max()
   assert err==0;diag[scene.name][item.name[0]]=float(err*1e3)
 assert len(diag[scene.name])==4
ctx.window.scene=list(bpy.data.scenes)[2]
b=ctx.view_layer.objects.active
assert b.name.startswith('体型调节')
keys=list(b.data.shape_keys.key_blocks)[1:]
assert all(k.value==0 for k in keys)
for a,ratios in [('O',[0,0,0]),('A',[1,0,0]),('B',[0,1,0]),('C',[0,0,1]),('BC',[0,.7,.3])]:
 for w,sk in zip(ratios,keys):sk.value=w
 ctx.view_layer.update()
 eo=b.evaluated_get(ctx.evaluated_depsgraph_get())
 q=np.array([v.co[:] for v in eo.data.vertices])
 goal=g[a] if a!='BC' else .7*g['B']+.3*g['C']
 err=np.abs(q-goal).max()*1e3
 assert err<.001,(a,err)
 diag[a]=float(err)
print('Reopened, max deviation (mm)',diag)
(d/'Audit/mixer.json').write_text(json.dumps(diag,ensure_ascii=False,indent=1),'utf8')
