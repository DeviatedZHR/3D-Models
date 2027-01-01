from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
from silk import panel,bind
from brooch import brooch
assert sha(src)=='077b52fd241f49657aede7b87209242012f9c06b272c157a09b21205cb75546d'
load(src)
stamp=args[0]
final=stamp=='final'
target=dst if final else D/'Temp'/(stamp+'.blend')
if final:assert not target.exists()
meta=dict(source=sha(src),blender=bpy.app.version_string,scenes={},inputs={p.relative_to(D).as_posix():sha(p)for p in list((D/'Ink').glob('*.png'))+[D/'Tools'/p for p in ['make.py','brooch.py','silk.py','materials.py','rig.py']]})
origin={k:next(sc for sc in B.scenes if sc.get('trial')==k+'G2')for k in 'AR'}
label=['原版','清简圆环','立体棱面','综合']
orn={h:brooch(h)for h in [1,2,3]}
def underlay(pose,old):
 # Re-seat only the blue underlay UVs exposed when the two original metal loops were removed.
 # Originals, texture image, fold attributes, shader graph and point coordinates are retained.
 lut={}
 for o in old.objects:
  if get(o) not in ['0937','0940','0974']or o.type!='MESH':continue
  n=get(o);ob=o.copy();ob.name=pose+' · 净底 / '+n;lut[n]=ob
  if n=='0974':continue
  me=ob.data=o.data.copy();me.name=ob.name+' · mesh'
  uv=me.uv_layers['PMX_UV'];oldlayer=me.uv_layers.new(name='Backup523')
  uv=me.uv_layers['PMX_UV']
  co=np.asarray([v.co[:]for v in me.vertices])*1000
  idx=np.array([v.vertex_index for v in me.loops]);x,y,z=co[idx].T
  orig=np.array([v.uv[:]for v in uv.data]);oldlayer.data.foreach_set('uv',orig.astype('f').ravel())
  u,v=(orig*4096).T; dest=orig.copy()
  if n=='0940':
   mask=(u>75)&(u<305)&(v<1956)&(v>1690)&(x<0)&(z>1259)
   dest[mask,0]=(282+(u[mask]-200)*.16)/4096
  else:
   mask=(u>1146)&(u<1352)&(v>3810)&(v<4060)&(x<0)&(z>1290)
   dest[mask,1]=(3801+(v[mask]-3850)*.115)/4096
   dest[mask,0]=(1164+(u[mask]-1175)*.49)/4096
  uv.data.foreach_set('uv',dest.astype('f').ravel())
  me.uv_layers.active=uv;uv.active_render=True
  me.update()
  meta.setdefault('underlayUV',{})[pose+n]=int(mask.sum())
 for md in lut['0974'].modifiers:
  if md.type=='NODES' and md.name.startswith('50'):
   md.node_group=md.node_group.copy()
   for nd in md.node_group.nodes:
    for pin in nd.inputs:
     if pin.type=='OBJECT'and pin.default_value and get(pin.default_value)in lut:pin.default_value=lut[get(pin.default_value)]
 return lut
for idx,pose in enumerate('AR'):
 old=origin[pose];newbase=underlay(pose,old)
 removed={'0957','0969','0970','0948','0949','0950'}
 assert len([o for o in old.objects if o.type=='MESH'and get(o)in removed])==6
 cache={}
 def obj(code,n,geo):
  key=(code,n)
  if key in cache:return cache[key]
  m,w,r,c=geo
  ob=B.objects.new(pose+' · '+code+' / '+{'Metal':'银饰','0948':'白带 +X','0949':'白带 −X','0950':'浅蓝长带'}[n],m)
  ob['id524']=n;ob['source_ids']='0957 0969 0970' if n=='Metal' else n
  bind(ob,old,n,w,r,c)
  cache[key]=ob
  return ob
 trials=[(0,0)]+[(h,t)for h in (1,2,3)for t in (1,2,3)]
 for j,(h,t)in enumerate(trials):
  key=pose+('H0' if not h else f'H{h}T{t}')
  if not final and 'mini'in args and (pose=='A' or t not in (0,3)):continue
  sc=B.scenes.new(f'{j+1+idx*10:02d}  {pose} / {key[1:]}   '+label[h])
  sc.world=old.world;sc.render.fps=24;sc['trial']=key
  cc=old.camera.copy();cc.data=cc.data.copy();cc.name=key+' / 镜头';sc.collection.objects.link(cc);sc.camera=cc
  for col in old.collection.children:
   c=B.collections.new(key+' / '+col.name)
   for o in col.objects:
    if o.type=='CAMERA' or (h and o.type=='MESH'and get(o)in removed):continue
    c.objects.link(newbase.get(get(o),o) if h else o)
   sc.collection.children.link(c)
  if h:
   c=B.collections.new('◆ '+key+' / 胸扣与飘带');sc.collection.children.link(c)
   c.objects.link(obj('H'+str(h),'Metal',(orn[h],None,None,0)))
   for n in ['0948','0949','0950']:
    ink='Blue' if n=='0950'else 'T'+str(t)
    c.objects.link(obj(ink,n,panel(n,ink)))
  sc.frame_set(1);camera(sc,'front')
  meta['scenes'][key]=sc.name
C.window.scene=B.scenes[meta['scenes']['RH3T3']]
for sc in list(B.scenes):
 if sc.name not in meta['scenes'].values():B.scenes.remove(sc)
for tx in list(B.texts):
 if tx.name.startswith('00 · V52.3'):B.texts.remove(tx)
t=B.texts.new('00 · V52.4 试衣说明')
t.write('基石少女 / V52.4    胸扣与飘带\n01–10 为标准 A 姿态，11–20 为自然垂臂，均使用 G0 身材、G2 翻领及新版细缎折边。H0 沿用 G2 整套旧件。每组其余九个场景按 H 与 T 排列。H1 清简圆环、H2 立体棱面、H3 综合。T1 圆弧、T2 菱角、T3 融合。F12 渲染。\n场景共用部分物体、网格和材质，独立改动前请另存并按需单用户化。静态造型审核用，R 组含局部静帧修正。新饰件已设置初始骨骼权重，动态碰撞、物理和运行版有待重算。\n原型 · 宁嗲我叫那路多。个人建模研究。')
for screen in B.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.overlay.show_overlays=False;space.shading.type='SOLID';space.shading.color_type='MATERIAL'
   space.region_3d.view_rotation=(.70710678,.70710678,0,0);space.region_3d.view_perspective='ORTHO';space.region_3d.view_location=(0,-.09,1.30);space.region_3d.view_distance=.74
C.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
meta['sha256']=sha(target);dump(D/('Audit/build.json'if final else 'Temp/'+stamp+'.json'),meta)
print('SAVED',target,flush=True)
if 'proof'in args:
 for key in ['RH3T3','RH1T3','RH2T3']:
  for a in (['front','detail','tilt','side'] if key=='RH3T3' else ['detail']):render(B.scenes[meta['scenes'][key]],key,a,True)
