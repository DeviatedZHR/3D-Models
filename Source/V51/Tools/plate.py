"""Build a local four-way study, and render orthographic plates without packing any reference PMX."""
import sys,bpy,math,os,json,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];T=D/'Temp';R=D/'Review'
sys.path.insert(0,str(D/'Tools'))
from reference import read_refs
args=sys.argv[sys.argv.index('--')+1:]
quality=args[0];test=quality=='test';save='save' in args
b=bpy.data
def idmat(s):
 if '虹膜' in s:return 1
 if '巩膜' in s or '凝光' in s:return 3
 if any(k in s for k in ('眼线','睑','眉','睫','眼尾','眼褶','鼻线','浅笑')):return 2
 if any(k in s for k in ('银发','刘海','银雾内层')):return 4
 if 'metal' in s or '磨银' in s or '铂银' in s:return 8
 return 0
def arr(seq,field,n,dtype='i'):
 a=np.empty(n*len(seq),dtype);seq.foreach_get(field,a);return a.reshape(-1,n) if n!=1 else a
def capture():
 bpy.ops.wm.open_mainfile(filepath=str(D.parent/'V50.1/Blender/game.blend'),load_ui=False,use_scripts=False)
 scene=bpy.context.scene;scene.frame_set(1)
 dg=bpy.context.evaluated_depsgraph_get()
 src={}
 for o in scene.objects:
  if o.type!='MESH' or not o.name.startswith('Game_') or o.name=='Game_0012':continue
  eo=o.evaluated_get(dg);mm=eo.data
  a=arr(mm.loops,'vertex_index',1)
  f=arr(mm.polygons,'loop_start',1)
  norms=arr(mm.corner_normals,'vector',3,'f') if mm.has_custom_normals else None
  lookup=np.array([idmat(m.name) for m in eo.material_slots])
  ids=lookup[arr(mm.polygons,'material_index',1)]
  src[o.name]=(a,f,norms,ids,arr(mm.polygons,'use_smooth',1,'?'))
 return src
src=capture()
bpy.ops.wm.read_factory_settings(use_empty=True)
b=bpy.data
bpy.context.preferences.filepaths.save_version=0
def shader(name,col,emit=0):
 ma=b.materials.new(name);ma.diffuse_color=(*col,1)
 ma.use_nodes=True
 tree=ma.node_tree;tree.nodes.clear()
 def node(t):return tree.nodes.new('ShaderNode'+t)
 link=tree.links.new
 out=node('OutputMaterial');d=node('BsdfDiffuse');d.inputs[0].default_value=(*col,1)
 end=d.outputs[0]
 if emit:
  mod=node('Emission');mod.inputs[0].default_value=(*col,1)
  mod.inputs[1].default_value=.6
  m=node('MixShader');m.inputs[0].default_value=emit;link(end,m.inputs[1]);link(mod.outputs[0],m.inputs[2]);end=m.outputs[0]
 link(end,out.inputs[0]);return ma
mats=[shader(*p) for p in [
 ('瓷灰',(.62,.65,.69),.055),('瞳',(.235,.29,.345),.45),('线',(.10,.135,.18),.35),('亮部',(.91,.94,.99),.45),('发束',(.386,.427,.476),.03),
 ('量体灰 · 连身',(.285,.36,.445),.04),('量体灰 · 下段',(.19,.25,.327),.05),('量体灰 · 边',(.105,.166,.229),.09),('配件',(.468,.503,.545),.04)]]
def assign(me,ids):
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',np.asarray(ids,dtype=np.int32))
def mesh(n,p,raw):
 a,f,no,ids,smooth=raw
 me=b.meshes.new(n);me.vertices.add(len(p));me.vertices.foreach_set('co',p.ravel())
 me.loops.add(len(a));me.loops.foreach_set('vertex_index',a)
 me.polygons.add(len(f));me.polygons.foreach_set('loop_start',f)
 me.polygons.foreach_set('use_smooth',smooth)
 me.update(calc_edges=True)
 if no is not None:me.normals_split_custom_set(no.tolist())
 assign(me,ids)
 return me
def fit_mat(k,me,ob):
 # Pure opaque colour partition on the original body, no shell geometry.
 p=arr(me.polygons,'center',3,'f')*1000;x,y,z=p.T
 u=abs(x);lift={'O':0,'A':16,'B':52,'C':31}[k]
 gate=1035+.86*lift
 suit=np.full(len(z),5,np.int32)
 suit[(z<gate)&(u<245)]=6
 suit[(z<gate+12)&(z>gate-14)&(u<245)]=7
 rest=np.load(D/'Audit'/'game-rest.npz')['q']*1000
 starts=arr(me.polygons,'loop_start',1)
 corners=rest[arr(me.loops,'vertex_index',1)]
 centres=np.add.reduceat(corners,starts,axis=0)/np.diff(np.r_[starts,len(corners)])[:,None]
 rx,_,rz=centres.T
 dist=.677*(abs(rx)-100.5)-.736*(rz-1328.6)
 suit[(u>270)&(dist>=333)&(dist<357)]=7
 suit[(z>=1392)|((u>270)&(dist>=357))]=0
 suit[(z<1392)&(z>1377)]=7
 suit[(z<195)&(z>=165)]=7
 # Use face assignment only for the body view. Keep body geometry unchanged.
 me.polygons.foreach_set('material_index',suit)
def light(sc,v,power,radius,color):
 li=b.lights.new('Soft daylight','SUN')
 li.energy=power;li.angle=radius;li.color=color
 ob=b.objects.new('Studio',li);sc.collection.objects.link(ob)
 ob.rotation_euler=Vector(v).to_track_quat('-Z','Y').to_euler()
 ob.location=(0,0,4);ob.hide_select=True
def setup(sc,name):
 sc.name=name
 sc.render.engine='CYCLES'
 sc.cycles.device='CPU'
 sc.cycles.samples=5 if test else 12
 sc.cycles.use_denoising=True
 sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1
 sc.render.resolution_percentage=100
 sc.render.use_compositing=False
 sc.render.use_sequencer=False
 sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 sc.world=b.worlds.new('冷灰环境')
 sc.world.use_nodes=True
 sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.67,.75,.88,1)
 sc.world.node_tree.nodes['Background'].inputs[1].default_value=.53
 cam=b.cameras.new('等距正交')
 camera=b.objects.new('正交相机',cam);sc.collection.objects.link(camera)
 cam.type='ORTHO';cam.clip_end=100
 sc.camera=camera
 camera.location=(0,-8,.878);camera.rotation_euler=(math.pi/2,0,0)
 light(sc,(-.77,.91,-1.16),2.72,.33,(1,.944,.874))
 light(sc,(.82,-.72,-.65),2.6,.46,(.74,.88,1.))
 light(sc,(.71,.68,.19),.64,.74,(.76,.85,1))
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 sc.unit_settings.system='METRIC'
 sc.unit_settings.length_unit='MILLIMETERS'
 return sc
suit=setup(bpy.context.scene,'01  ·  体型灰模    现款   /   A   /   B   /   C')
coat=setup(b.scenes.new('coat'),'02  ·  原衣随形    现款   /   A   /   B   /   C')
names={'O':'现款 V50.1-G1','A':'A 轻盈','B':'B 均衡','C':'C 充实','D':'女管理员','X':'小刻'}
def root(sc,k):
 coll=b.collections.new(names[k]); sc.collection.children.link(coll)
 o=b.objects.new(names[k]+' · 原点',None);coll.objects.link(o);o.empty_display_size=.06
 return o
def place(pa,me,n):
 ob=b.objects.new(n,me);pa.users_collection[0].objects.link(ob)
 ob.parent=pa;return ob
rows={'form':{},'coat':{}}
faces={};bodies={}
for k in 'OABC':
 a=rows['form'][k]=root(suit,k)
 c=rows['coat'][k]=root(coat,k)
 with np.load(T/f'fit-{k}.npz') as ar:
  for name,raw in sorted(src.items()):
   i=int(name[-4:]);head=9<=i<=558;feet=961<=i<=964
   if name not in faces or not(head or feet):
    me=mesh(k+' · '+name,ar[name],raw)
    if head or feet:faces[name]=me
   else:me=faces[name]
   place(c,me,k+' / 原衣 · '+str(i))
   if head or feet:place(a,me,k+' / '+str(i))
   elif i==972:
    m=me.copy();m.name=k+' / 0972'
    ob=place(a,m,k+' / 连续体 · 0972')
    fit_mat(k,m,ob)
    bodies[k]=ob
def layout(sc,group,ang,px=756):
 n=len(group);cell=1.36;h=1.86
 for j,ob in enumerate(group.values()):
  ob.location=((j-(n-1)*.5)*cell,0,0);ob.rotation_euler.z=math.radians(-ang)
 sc.camera.data.ortho_scale=cell*n
 sc.render.resolution_x=px*n;sc.render.resolution_y=round(px*h/cell)
 sc.camera.location.z=.876
 sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1
if save:
 # Persist only the user's own four versions. PMXs have not been read into the scene.
 for sc,typ in [(suit,'form'),(coat,'coat')]:
  layout(sc,rows[typ],0)
  sc['V51']='独立灰模 · 形体选择专用 · 非绑定底版 · 现款 / A / B / C'
  sc.render.filepath='//../Temp/'+typ+'.png'
  sc.render.film_transparent=False
  sc.world.color=(.55,.59,.65)
 bpy.context.window.scene=suit
 for screen in b.screens:
  for ar in screen.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.overlay.show_overlays=False
    sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
    sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
    rv=sp.region_3d;rv.view_location=(0,0,.86);rv.view_distance=4.05
    rv.view_rotation=Matrix.Rotation(math.pi/2,4,'X').to_quaternion();rv.view_perspective='ORTHO'
 info=b.texts.new('V51 · 阅读.md')
 info.write('仅供形体判断。场景 01 从左到右为 V50.1、A、B、C。色块是 0972 表面量体标识。场景 02 是同一形变场下的原衣示意。四组均为静态网格。请在 V51 工作副本继续制作，勿从灰模回写。原型 · 宁嗲我叫那路多。仅限个人研究。')
 o=D/'Blender'/'V51-四组灰模.blend'
 if o.exists():
  import hashlib
  prev=T/'Trial01'/'Blender'/o.name
  assert prev.is_file() and hashlib.sha256(prev.read_bytes()).digest()==hashlib.sha256(o.read_bytes()).digest()
 bpy.ops.wm.save_as_mainfile(filepath=str(o),compress=True)
 for sc in [suit,coat]:sc.render.film_transparent=True
if 'refs' in args:
 for k,p,F,mats0,bon,s in read_refs():
  f=F[:,::-1].astype(np.int32)
  ids=np.zeros(len(f),np.int32);keep=np.ones(len(f),bool)
  for n,tx,i,j,d,fl in mats0:
   if n in ['目影','发影']:keep[i:j]=False
   ids[i:j]={'目':1,'睫眉':2,'目白':3,'目HL':3,'口内':1,'发':4,'尾':4}.get(n,0)
  ma=b.meshes.new(k);v=p[:,[0,2,1]].astype(float)*s*.001
  ma.from_pydata(v.tolist(),[],f[keep].tolist());ma.update()
  ma.polygons.foreach_set('use_smooth',np.ones(int(keep.sum()),bool))
  ma.normals_split_custom_set_from_vertices(p[:,[3,5,4]].tolist());assign(ma,ids[keep])
  holder=rows['coat'][k]=root(coat,k)
  place(holder,ma,k)
rows['coat']={i:rows['coat'][i]for i in 'DOABCX' if i in rows['coat']}
for ang in [int(v)for v in args if v.lstrip('-').isnumeric()]:
 for typ,sc in [('form',suit),('coat',coat)]:
  if 'onlycoat' in args and typ!='coat':continue
  if 'onlyform' in args and typ!='form':continue
  layout(sc,rows[typ],ang,320 if test else 816)
  sc.render.image_settings.file_format='PNG' if test else 'WEBP'
  sc.render.image_settings.quality=95
  sc.render.image_settings.color_mode='RGBA'
  sc.render.filepath=str((T if test else R)/(f'{typ}-{ang}'+('.png' if test else '.webp')))
  sc.render.film_transparent=True
  bpy.context.window.scene=sc
  bpy.context.view_layer.update()
  bpy.ops.render.render(write_still=True,scene=sc.name)
  print('Done',typ,ang,flush=True)
