import sys,math,bpy,numpy as np,json,time
from pathlib import Path
from mathutils import Vector,Euler
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
b=v.parent/'shared/v30';ref=v.parent/'shared/v31'
def link(d):
 o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);return o
if tag=='PMX':
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
 arr=np.load(ref/'src.npz');src=json.loads((ref/'source.json').read_text('utf8'))
 mesh=bpy.data.meshes.new('source')
 mesh.from_pydata((arr['P']*.0807).tolist(),[],arr['F'][:,[0,2,1]].tolist())
 mesh.update(); o=link(mesh)
 uv=arr['UV'].copy();uv[:,1]=1-uv[:,1]
 mesh.uv_layers.new().data.foreach_set('uv',uv[arr['F'][:,[0,2,1]]].ravel().astype('f'))
 for k,m in enumerate(src['materials']):
  M=bpy.data.materials.new(m['name']);M.use_nodes=True;tr=M.node_tree
  tx=tr.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(v.parents[1]/'References/Keystone_MMD_Original/白毛少女'/m['texture']))
  em=tr.nodes.new('ShaderNodeEmission');tr.links.new(tx.outputs[0],em.inputs[0]);tr.links.new(em.outputs[0],tr.nodes.get('Material Output').inputs[0]);mesh.materials.append(M)
 mesh.polygons.foreach_set('material_index',arr['mat'].astype('i'))
else:
 path= (v.parent/'v34' if tag=='V34' else v)/('master.blend' if not tag.startswith('test') else 'draft.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'));bpy.context.window.scene=s
 for sc in list(bpy.data.scenes):
  if s!=sc:bpy.data.scenes.remove(sc)
 bpy.data.orphans_purge(do_recursive=True)
 lamp=bpy.data.objects['13 · Studio'];lamp['StudioBacklight']=float('neutral' not in args);lamp.update_tag();s.frame_set(s.frame_current)
if 'flip' in args:
 d=Vector((.788,-.536,.311)).normalized()
 if 'KeyX34' in lamp:
  for k,x in zip('XYZ',d):lamp['Key'+k+'34']=float(x)
  lamp.update_tag();s.frame_set(s.frame_current)
 else:s.objects['主光 · 天光'].rotation_euler=d.to_track_quat('Z','Y').to_euler()
if tag!='PMX':print('direction',tuple(s.objects['主光 · 天光'].matrix_world.to_quaternion()@Vector((0,0,1))),flush=True)
if 'simplify' in args:
 for o in s.objects:
  if o.type in {'MESH','CURVE'} and max((o.matrix_world@Vector(x)).z for x in o.bound_box)<1.16:o.hide_render=True
if 'nocurl' in args:
 for o in s.objects:
  if o.name.startswith('银发 · 22'):o.hide_render=True
if 'noliner' in args:
 for o in s.objects:
  if o.name.startswith('银发 · 11 额角内衬'):o.hide_render=True
if 'clay' in args:
 m=bpy.data.materials.new('Soft ceramic');m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.43,.48,.55,1.);bs.inputs['Roughness'].default_value=.73
 for layer in s.view_layers:layer.material_override=m
 for o in s.objects:
  if o.type=='LIGHT' or o.name.startswith(('WGT','轮廓 · 下颌')):o.hide_render=True
 s.world=bpy.data.worlds.new('soft');s.world.color=(.4,.43,.49)
 for xyz,e,size,tint in [((-1.2,-1.54,2.54),60,1.25,(1.,.95,.86)),((1.45,.97,2.4),85,1.18,(.80,.85,1)),((.42,-1.34,.65),15,.88,(.9,.93,1))]:
  L=link(bpy.data.lights.new('Octa','AREA'));L.location=Vector(xyz);L.rotation_euler=(Vector((0,0,1.44))-L.location).to_track_quat('-Z','Y').to_euler();L.data.energy=e;L.data.size=size;L.data.color=tint
 s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1
s.render.engine='CYCLES';args.append('gpu')
exec((b/'rig/gpu.py').read_text('utf-8-sig'))
s.cycles.device=DEVICE;s.cycles.samples=4 if tag=='PMX' or tag.startswith('test')else 12;s.cycles.use_denoising=tag!='PMX';s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.use_persistent_data=True;s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=link(bpy.data.cameras.new('33 | Orthographic'));s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
marks={k:(720,1080,(0,0,.839),1.837,az,el) for k,az,el in [('front',0,0),('back',180,0),('R45',45,0),('L45',-45,0),('L90',-90,0),('R90',90,0),('L30',-30,0),('R30',30,0),('over',0,24),('under',0,-19)]}
marks.update({
'chest':(1024,832,(0,0,1.225),.588,0,0),'dress':(960,868,(0,0,.94),.636,0,0),
'sleeve':(972,968,(.267 if tag!='PMX' else .293,.00,1.179 if tag!='PMX' else 1.202),.575,24,3),
'cuff':(896,784,(-.37 if tag!='PMX' else -.426,.0,1.04 if tag!='PMX' else 1.073),.331,-36,-15),
'socks':(752,914,(0,0,.30),.659,20,0),'shoes':(972,660,(0,-.035,.091),.390,-32,17),
'collar':(992,680,(0,-.019,1.314),.438,-22,6),'waist':(990,823,(0,-.08,1.042),.432,26,2)})
marks.update({'H'+k:(798,824,(0,.007,1.527),.400,az,el) for k,az,el in [('front',0,0),('L30',-30,0),('R30',30,0),('L45',-45,0),('R45',45,0),('L90',-90,0),('R90',90,0),('back',180,0),('over',0,28),('under',0,-19),('backL',-135,0),('backR',135,0)]})
marks.update({'torso':(1024,918,(0,0,1.388),.650,0,0),'legs':(644,1012,(0,0,.512),1.035,0,0),'legside':(644,1012,(0,0,.512),1.035,90,0),'leg45':(644,1012,(0,0,.512),1.035,45,0),'nape':(910,680,(-.060,.026,1.470),.292,-110,-3),'temple':(900,686,(-.05,-.032,1.523),.275,-32,4),'bangs':(1036,652,(0,-.032,1.566),.285,0,0),'face':(920,930,(0,-.01,1.526),.313,0,0)})

marks.update({
'ring':(856,820,(-.460 if tag!='PMX' else -.506,.019,.917 if tag!='PMX' else .990),.276,-134,8),
'ankle':(760,1016,(0,.015,.306),.642,0,0),
'fasten':(960,772,(-.027,-.032,1.05),.474,-24,5),
'fashion':(922,1134,(0,0,1.192),1.045,0,0),
'mid':(908,968,(0,.0,1.032),.756,0,0),
'trim':(1050,924,(.017,-.025,1.169),.444,0,0),
'hip':(880,978,(0,0,1.00),.694,-33,0),
'bow':(884,856,(0,-.06,1.249),.284,-10,8),
'belt':(892,954,(0,.048,1.054),.472,153,5),
'join':(952,876,(-.27,.025,1.20),.526,-38,13),
'forearm':(992,840,(.383 if tag!='PMX' else .425,.026,1.018 if tag!='PMX'else 1.063),.495,32,15),
'knees':(960,1000,(0,0,.583),.538,0,0),
'kneeangle':(960,1000,(0,0,.583),.538,-40,0),
'locking':(916,820,(0,.02,1.445),.367,138,-15),
'underhair':(916,820,(0,.02,1.445),.367,-128,-14),
'mirror':(980,1090,(0,.02,1.314),.82,-42,0)
})
marks.update({'eyes':(1200,504,(0,-.05,1.509),.178,0,0),'wing':(840,1024,(.267,.12,.856),.683,153,4),'plume':(880,1024,(0,.07,.896),1.14,180,0),'iris':(1040,642,(-.037,-.045,1.507),.101,-16,1),'clasp':(936,900,(-.002,-.095,1.248),.178,6,5),'studio':(1020,1260,(0,0,1.417),.571,-24,4)})
marks.update({'sideL':(1096,1064,(-.027,.014,1.502),.301,-76,5),'sideR':(1096,1064,(.027,.014,1.502),.301,76,5),'stitch':(1024,1064,(.115,-.018,1.012),.492,54,7),'hem':(1112,876,(0,.04,.919),.625,156,7),'hood':(1050,864,(.131,.015,1.243),.405,64,12),'layer':(1096,675,(0,0,.88),.377,0,0),'layer45':(1096,675,(0,0,.88),.377,39,3),'layerback':(1096,675,(0,0,.88),.377,180,0)})
if 'isolayer' in args:
 for o in s.objects:
  if o.type in {'MESH','CURVE','SURFACE','FONT'} and not o.name.startswith('35 · 安全裤'):o.hide_render=True
initial=marks.copy()
direct=Vector([lamp['Key'+k+'34']for k in 'XYZ'])
for tag,choose in [('V35','front face torso wing'),('V35','flip face torso wing studio'),('V35','L30 R30 L45 R45 L90 R90 back over under heads studio eyes iris plume bow chest ankle ring forearm hip fashion underhair mirror shoes socks knees clasp nape sideL sideR hem stitch hood'),('V35','neutral front torso hip knees underhair bow face iris wing studio'),('beauty','all'),('orbit','all')]:
 args=choose.split()
 marks=initial.copy();s.cycles.samples=12
 lamp['StudioBacklight']=float('neutral' not in args)
 d=Vector((.788,-.536,.311)).normalized() if 'flip' in args else direct
 for key,x in zip('XYZ',d):lamp['Key'+key+'34']=float(x)
 lamp.update_tag();s.frame_set(s.frame_current);bpy.context.view_layer.update()
 print(tag,choose,tuple(s.objects['主光 · 天光'].matrix_world.to_quaternion()@Vector((0,0,1))),flush=True)
 if tag=='orbit':s.cycles.samples=4
 if tag=='orbit':marks={'%02d'%j:(424,640,(0,.007,.840),1.842,j*7.5,0) for j in range(48)}
 if tag=='beauty':
  marks={'front':(1440,2160,(0,.005,.840),1.801,0,0),'oblique':(1440,2160,(0,.005,.840),1.801,-32,0),'portrait':(1580,1820,(0,-.015,1.306),.806,22,2)}
  s.cycles.samples=24
 for k,(w,h,ct,scale,az,el) in marks.items():
  if 'all' not in args and k not in args and not ('heads' in args and k.startswith('H')):continue
  out=v/'views'/(tag+('_N' if 'neutral' in args else '_R' if 'flip' in args else '_C' if 'clay' in args else ''))/(k+'.png');out.parent.mkdir(exist_ok=True,parents=True)
  s.render.resolution_x=w;s.render.resolution_y=h;C.data.ortho_scale=scale
  R=Euler((math.radians(90-el),0.,math.radians(az))).to_matrix()
  C.matrix_world=R.to_4x4();C.location=Vector(ct)+R@Vector((0,0,2.7));s.render.filepath=str(out)
  bpy.ops.render.render(write_still=True,scene=s.name);print('RENDERED',k,flush=True)
s.render.use_persistent_data=False
