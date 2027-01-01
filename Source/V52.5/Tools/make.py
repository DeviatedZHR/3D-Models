from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
import mount,ink525,check
assert sha(src)==check.SOURCE
load(src)
stamp=args[0];final=stamp=='final'
target=dst if final else D/'Temp'/(stamp+'.blend')
if final:assert not target.exists()
meta=dict(source=sha(src),blender=bpy.app.version_string,scenes={},inputs={})
bytrial={s['trial']:s for s in B.scenes}
piece=lambda s,n:next(o for o in s.objects if get(o)==n and o.type=='MESH')
def silk_fit(o):
 n=get(o)
 for v in o.data.vertices:
  x,y,z=np.array(v.co)*1000;q=1317-z
  if n!='0950':
   f=np.clip((13-q)/13,0,1)**2
   x*=1-.19*f
   # Both petals gather at the socket before their separate folds open out.
   if q<26:
    k=v.index//31;v0=o.data.vertices[k*31]
    u=(v.index%31)/30
    a0=np.clip((k-6.21)/5.12,0,1)
    lo=.36+4.31*(1-a0*a0*(3-2*a0))+np.sign(x)*1.3*math.sin(k*.1)*min(1,(k*6/64)**2*(3-2*min(1,k*6/64)))
    x=np.sign(x)*max(.25,abs(x)-max(0,lo-.43)*(1-.19*f)*(1-u)**1.45)
   y+=f*4.5
   z+=f*1.72
  v.co=np.array([x,y,z])*.001
 o.data.update()
def model(p):
 base=bytrial[p+'H2T3'];old=bytrial[p+'H0']
 sc=B.scenes.new(p+'H21');sc.world=base.world;sc.render.fps=24
 for col in [base.collection,*base.collection.children]:
  dest=B.collections.new(p+'21 / '+col.name.split('/')[-1]);sc.collection.children.link(dest)
  for o in col.objects:
   n=get(o);ob=o
   if o.type=='CAMERA':
    ob=o.copy();ob.data=o.data.copy();sc.camera=ob
   elif n in ['Metal','0948','0949','0950']:
    ob=o.copy()
    if n=='Metal':
     ob.data=mount.build(piece(old,'0957'),o)
     g=ob.vertex_groups.new(name='V36-Rigid-Chest');g.add(list(range(len(ob.data.vertices))),1,'REPLACE')
     ob.name=p+' / H2.1 · 星芒银饰'
    else:
     ob.data=o.data.copy();ob.name=p+' / H2.1 · '+n;ob.data.name=ob.name+' · silk'
     ink525.restore(ob,piece(old,n))
     silk_fit(ob)
   dest.objects.link(ob)
 return sc
scenes={}
for p in ('R' if 'mini'in args else 'RA'):
 sc=model(p);scenes[p+'H21']=sc
 if not 'mini'in args:
  scenes[p+'H0']=bytrial[p+'H0'];scenes[p+'H2']=bytrial[p+'H2T3']
def raised(sc,key):
 from raise_pose import raise_pose
 C.window.scene=sc
 dest=B.scenes.new(key);dest.world=sc.world;dest.render.fps=24
 lut={}
 for col in [sc.collection,*sc.collection.children]:
  c=B.collections.new(key+' / '+col.name.split('/')[-1]);dest.collection.children.link(c)
  for o in col.objects:
   if o not in lut:
    ob=o.copy();lut[o]=ob
    if o.type in {'CAMERA','ARMATURE'}:ob.data=o.data.copy()
    if o.type=='CAMERA':dest.camera=ob
   c.objects.link(lut[o])
 for o,ob in lut.items():
  if o.parent in lut:ob.parent=lut[o.parent]
  for md in ob.modifiers:
   if hasattr(md,'object')and md.object in lut:md.object=lut[md.object]
   if md.type=='NODES'and md.node_group and md.name.startswith('50'):
    md.node_group=md.node_group.copy()
    for nd in md.node_group.nodes:
     for pin in nd.inputs:
      if pin.type=='OBJECT'and pin.default_value in lut:pin.default_value=lut[pin.default_value]
  for c in ob.constraints:
   if hasattr(c,'target') and c.target in lut:c.target=lut[c.target]
 C.window.scene=dest;dest.frame_set(1);C.view_layer.update()
 dest['trial']=key
 meta.setdefault('overhead',{})[key]=raise_pose(dest)
 if key.endswith('21'):
  # Pose-only flex at the hinged tips. No change to the resting silver or the G2 cloth.
  ob=piece(dest,'Metal');ob.data=ob.data.copy()
  ob.shape_key_add(name='Basis',from_mix=False)
  sh=ob.shape_key_add(name='V525_WingLift',from_mix=False)
  for v in sh.data:
   x,y,z=np.array(v.co)*1000
   a=np.clip((abs(x)-43)/24,0.,1.)*np.clip((z-1311)/12,0.,1.)
   v.co.y-=.0075*a*a*(3-2*a)
  sh.value=1;ob.data.update()
  C.view_layer.update()
 return dest
if 'mini'not in args and 'flat'not in args:
 for h in ['H0','H2','H21']:scenes['U'+h]=raised(scenes['A'+h],'U'+h)
for k,sc in scenes.items():
 j='RAU'.index(k[0])*3+['H0','H2','H21'].index(k[1:])+1
 sc.name=f'{j:02}  '+dict(R='垂臂',A='A 字',U='举臂')[k[0]]+'  /  '+dict(H0='H0 原版',H2='H2 · T3',H21='H2.1 星芒')[k[1:]]
 sc['trial']=k;sc.frame_set(1);camera(sc,'front');meta['scenes'][k]=sc.name
C.window.scene=scenes['RH21']
for sc in list(B.scenes):
 if sc not in scenes.values():B.scenes.remove(sc)
for t in list(B.texts):
 if t.name.startswith('00 · V52.4'):B.texts.remove(t)
t=B.texts.new('00 · V52.5 说明')
t.write('基石少女   /   V52.5    •    胸扣审阅\n01–03 垂臂，04–06 A 字，07–09 举臂。各组顺序为原版 H0、H2（保留 T3 对照）、H2.1（恢复原版穿带环与丝带纹样）。第 1 帧 F12 正面。\n沿用 G0 / G2 及细缎折边。举臂为独立试衣姿态。请另存并按需单用户化后编辑。静态建模审阅，未运行动态解算。\n原型 · 宁嗲我叫那路多。个人建模研究。')
for screen in B.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.overlay.show_overlays=False;space.shading.type='SOLID';space.shading.color_type='MATERIAL'
   space.region_3d.view_rotation=(.70710678,.70710678,0,0);space.region_3d.view_perspective='ORTHO';space.region_3d.view_location=(0,-.09,1.30);space.region_3d.view_distance=.71
C.view_layer.update()
for k,sc in scenes.items():
 if not k.endswith('21'):continue
 g=check.meshdata(sc);data=check.contacts(g,{'Metal'})
 print('PROBE',k,data['hits'],data['examples'],flush=True)
 dump(D/'Temp'/(stamp+'-'+k+'.json'),data)
if 'nosave'not in args:
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
 meta['sha256']=sha(target)
 meta['inputs']={p.relative_to(D).as_posix():sha(p)for p in (D/'Tools').glob('*.py') if p.stem in ('rig','ink525','mount','make','raise_pose')}
 dump(D/('Audit/build.json'if final else 'Temp/'+stamp+'.json'),meta)
if 'proof'in args:
 for a in ['match','side','front','r90','detail']:render(scenes['RH21'],'RH21',a,True)
