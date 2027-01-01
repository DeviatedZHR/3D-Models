"""Build a local four-way study, and render orthographic plates without packing any reference PMX."""
import sys,bpy,math,os,json,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];T=D/'Temp';R=D/'Review'
sys.path.insert(0,str(D/'Tools'))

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
 rest=np.load(D.parent/'V51/Audit/game-rest.npz')['q']*1000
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
 sc.cycles.samples=4 if test else 12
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
def root(sc,k):
 coll=b.collections.new(names[k]); sc.collection.children.link(coll)
 o=b.objects.new(names[k]+' · 原点',None);coll.objects.link(o);o.empty_display_size=.06
 return o
def place(pa,me,n):
 ob=b.objects.new(n,me);pa.users_collection[0].objects.link(ob)
 ob.parent=pa;return ob

names={'D':'D · 量体','1':'D1 · 原型收腰','2':'D2 · 纵向开襟','3':'D3 · 短摆束腰','A':'A · 轻盈','B':'B · 均衡'}
sc=setup(bpy.context.scene,'01    体型与试衣    /    D    D1    D2    D3')
main={}
shared={}
for k in 'D123':
 rootobj=main[k]=root(sc,k)
 with np.load(T/('fit-'+('1' if k=='D' else k)+'.npz')) as ar:
  for name,raw in sorted(src.items()):
   i=int(name[-4:]);head=9<=i<=558;feet=961<=i<=964
   if k=='D' and not (head or feet or i==972):continue
   if name in shared:me=shared[name]
   else:
    me=mesh(k+' · '+name,ar[name],raw)
    if head or feet:shared[name]=me
   ob=place(rootobj,me,k+' / '+str(i))
   if k=='D' and i==972:fit_mat('B',me,ob)
from mathutils.bvhtree import BVHTree
extras=np.load(T/'trims.npz')
check={}
for key,label in [('D2_R','银边 · 左'),('D2_L','银边 · 右'),('D3_Yoke','V 形束腰片'),('D3_Clasp','菱形扣')]:
 k=key[1]
 me=b.meshes.new(label);me.from_pydata(extras[key+'_p'].tolist(),[],extras[key+'_f'].tolist())
 me.update();assign(me,extras[key+'_m'])
 for f in me.polygons:f.use_smooth='Clasp' not in key
 obj=place(main[k],me,k+' / '+label)
 obj['V51.1']='独立裁片 · 静态研究 · 无动画绑定'
 def tree(ms):
  ms.calc_loop_triangles()
  return BVHTree.FromPolygons([v.co[:]for v in ms.vertices],[tuple(t.vertices)for t in ms.loop_triangles],all_triangles=True)
 b0=tree(me);hits={}
 for o in main[k].children:
  if o==obj:continue
  if o.name.split(' / ')[-1] in ('940','946','948','949','950','952','953','972','944','975','V 形束腰片'):
   pairs=b0.overlap(tree(o.data))
   if pairs:hits[o.name]=len(pairs)
 check[key]=hits
print('Trim overlaps',check)
(D/'Audit/trims.json').write_text(json.dumps(check,ensure_ascii=False,indent=1),'utf8')
def layout(sc,group,ang,px=816):
 n=len(group);cell=1.36;h=1.86
 for j,ob in enumerate(group.values()):
  ob.location=((j-(n-1)*.5)*cell,0,0);ob.rotation_euler.z=math.radians(-ang)
 sc.camera.data.ortho_scale=cell*n
 sc.render.resolution_x=px*n;sc.render.resolution_y=round(px*h/cell)
 sc.camera.location.z=.876;sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1
def group(k,id):
 if not id.isdigit():return '07   新增嵌线与束腰'
 i=int(id)
 if i==972:return '01   身体'
 if 9<=i<=558:return '00   头发与五官'
 if i in (946,975,973,947,945):return '02   内搭与内裙'
 if i in (944,951,952,953):return '03   侧裙与扣件'
 if i in (937,940,943,974):return '04   外套与肩缝'
 if i in (935,936,938,939,941,942,954,955,956):return '05   连肩袖与袖口'
 if 959<=i<=966:return '08   鞋袜'
 if 610<=i<845 or 1<=i<=8:return '09   腰袢与长飘带'
 return '06   领饰与小件'
def organize():
 for k,rootob in main.items():
  outer=rootob.users_collection[0]
  cols={}
  for item in list(rootob.children):
   cat=group(k,item.name.split(' / ')[-1])
   if cat not in cols:
    col=cols[cat]=b.collections.new(k+'  '+cat);outer.children.link(col)
   cols[cat].objects.link(item);outer.objects.unlink(item)
def stages():
 # Three successive layers on top of an opaque measuring suit, with the fourth panel fully dressed.
 view=setup(b.scenes.new('stages'),'02    D3 分层    /    量体    内搭    束腰与侧裙    全装')
 r={};gray=next(o.data for o in main['D'].children if '972' in o.name)
 pin=['量体','内搭','束腰与侧裙','全装']
 for n in range(4):
  col=b.collections.new('分层 0'+str(n+1)+' · '+pin[n]);view.collection.children.link(col)
  a=b.objects.new(pin[n],None);col.objects.link(a);r[n]=a
  for ob in main['3'].children:
   i=ob.name.split(' / ')[-1]
   cat=group('3',i)[:2]
   take=cat in ('00','01','08') or n>=1 and cat=='02' or n>=2 and (cat=='07' or i in ('944','951','952')) or n==3
   if take:place(a,gray if n<3 and i=='972' else ob.data,'分层 '+str(n)+' / '+i)
 layout(view,r,0)
 view.render.filepath='//../Temp/层次.png'
 return view,r
if save:
 organize()
 view,st=stages()
 layout(sc,main,0)
 sc.render.filepath='//../Temp/D.png'
 sc.render.film_transparent=False
 sc.world.color=(.55,.59,.65)
 bpy.context.window.scene=sc
 for screen in b.screens:
  for ar in screen.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.overlay.show_overlays=False
    sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
    sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
    rv=sp.region_3d;rv.view_location=(0,0,.86);rv.view_distance=4.05
    rv.view_rotation=Matrix.Rotation(math.pi/2,4,'X').to_quaternion();rv.view_perspective='ORTHO'
 info=b.texts.new('V51.1 · 阅读.md')
 info.write('独立试衣。D 量体 / D1 保留原型 / D2 纵向开襟 / D3 短摆束腰。量体色块不增加几何。三套共用完全相同的 D 身体。原型 · 宁嗲我叫那路多。仅限个人研究，静态对照，无动画缓存。')
 info.write('\n场景 02 展示 D3 从量体、内搭到束腰及全装的过程。场景 01 可以按集合分别显示肩缝、衣袖、内裙与配件。')
 o=D/'Blender'/'V51.1-三套试衣.blend'
 assert not o.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(o),compress=True)
for ang in [int(v)for v in args if v.lstrip('-').isnumeric()]:
 layout(sc,main,ang,392 if test else 816)
 sc.render.image_settings.file_format='PNG' if test else 'WEBP'
 sc.render.image_settings.quality=96
 sc.render.film_transparent=True
 sc.render.filepath=str((T if test else R)/(f'look-{ang}'+('.png' if test else '.webp')))
 bpy.context.window.scene=sc;bpy.context.view_layer.update()
 bpy.ops.render.render(write_still=True,scene=sc.name)
 print('Done',ang,flush=True)
if save:
 layout(view,st,-25)
 view.render.image_settings.file_format='WEBP';view.render.image_settings.quality=96
 view.render.film_transparent=True;view.render.filepath=str(R/'layers.webp')
 bpy.context.window.scene=view;bpy.context.view_layer.update()
 bpy.ops.render.render(write_still=True,scene=view.name)
 print('Done layer plate',flush=True)
