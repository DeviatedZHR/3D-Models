"""V52.8 detached accessory study. Run in Blender background, no scene is ever saved.
-- demo uses RH0/RR2 from V52.7 in Temp. -- fast trims preview renders.
-- H0 R2 D2 limits selected versions. -- skip reuses previous approved frames only.
"""
from pathlib import Path
import bpy, numpy as np, sys, math, hashlib, time, json
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
preview='demo' in args or 'trial' in args
tmp=D/'Temp'
out=tmp/'parts-preview' if preview else D/'Parts'
out.mkdir(parents=True,exist_ok=True)
src=tmp/'trial.blend' if 'trial'in args else next(((D.parent/'V52.7' if preview else D)/'Blender').glob('*.blend'))
C,B=bpy.context,bpy.data
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
def key(o):return o.get('id524',o.get('id523',''))
pick={s['trial']:s for s in B.scenes}
allcodes=['H0','R2','C1','C2','C3','D1','D2','D3']
codes=[c for c in allcodes if c in args] or (allcodes[:2] if 'demo' in args else allcodes)
angles=list(range(0,360,45))
ref=Vector((0.,-.125,1.316))
rot=Matrix.Rotation(math.radians(-43.6),3,'X')
gray=B.materials.new('V528 • clay proof')
gray.use_nodes=True
bs=next(n for n in gray.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(.274,.274,.274,1.)
bs.inputs['Roughness'].default_value=.61
bs.inputs['Metallic'].default_value=0.
info=dict(blend=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),views=angles,radians=math.radians(43.6),note='One shared 43.6 degree reference tilt in all detached views. No individual part normalisation. Exploded spacing is illustrative.',pivot=list(ref),cases={})
def case(code):
 t=pick['R'+code]
 C.window.scene=t;t.frame_set(1);C.view_layer.update()
 sc=B.scenes.new('Study '+code)
 sc.world=t.world
 meshes={}
 dg=C.evaluated_depsgraph_get()
 expected=['0957','0969','0970']if code=='H0' else ['Metal','Seat','Pin']
 data=info['cases'][code]=dict(components={},images={})
 for o in t.objects:
  if o.type=='LIGHT':
   sc.collection.objects.link(o)
  if o.type!='MESH' or key(o)not in expected:continue
  ev=o.evaluated_get(dg)
  m=B.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
  ob=B.objects.new('Proof • '+key(o),m);sc.collection.objects.link(ob)
  ob.matrix_world=ev.matrix_world.copy()
  assert np.max(np.abs(np.array(ob.matrix_world)-np.eye(4)))<1.e-5
  assert all(s for s in m.materials)
  meshes[key(o)]=ob
  data['components'][key(o)]=dict(v=len(m.vertices),faces=len(m.polygons),materials=[s.name for s in m.materials])
 assert set(meshes)==set(expected)
 cam=B.objects.new('Proof • camera',B.cameras.new('Proof • orthographic'));sc.collection.objects.link(cam);sc.camera=cam
 C.window.scene=sc
 # Shoulder light, fixed in the same place for every camera and every version,
 # to show the reverse fastening in the absence of the white dress bounce.
 lamp=B.lights.new('Proof • reverse softbox','AREA');lamp.shape='RECTANGLE'
 lamp.size=.52;lamp.size_y=.95;lamp.energy=13.
 backlight=B.objects.new(lamp.name,lamp);sc.collection.objects.link(backlight)
 backlight.location=ref+rot@Vector((.31,.66,.24))
 backlight.rotation_euler=(ref-backlight.location).to_track_quat('-Z','Y').to_euler()
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=True;sc.cycles.samples=3 if 'fast'in args else 6;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.use_adaptive_sampling=True
 r=sc.render;r.use_persistent_data=True;r.use_compositing=False;r.use_sequencer=False
 r.film_transparent=True;r.image_settings.file_format='WEBP';r.image_settings.color_mode='RGBA';r.image_settings.quality=97
 sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
 r.resolution_percentage=58 if 'fast'in args else 100
 cam.data.type='ORTHO';cam.data.clip_start=.001;cam.data.clip_end=10
 def snap(angle,clay=False,explode=False):
  suffix='explode'if explode else ('gray' if clay else '')+str(angle)
  path=out/(code+'-'+suffix+'.webp')
  r.resolution_x,r.resolution_y=(2400,1000)if explode else(864,864)
  cam.data.ortho_scale=.47 if explode else .19
  yaw=math.radians(angle);pitch=math.radians(8 if explode else 0)
  # Columns of camera rotation matrix in world coordinates.
  xx=rot@Vector((math.cos(yaw),math.sin(yaw),0))
  zz=rot@Vector((math.sin(yaw)*math.cos(pitch),-math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
  yy=zz.cross(xx)
  cam.rotation_euler=Matrix((xx,yy,zz)).transposed().to_euler()
  cam.location=ref+zz*2.2
  C.view_layer.update()
  points=np.concatenate([np.array([v.co[:] for v in ob.data.vertices])for ob in meshes.values()])
  uv=(points-np.array(ref))@np.array([xx,yy]).T / cam.data.ortho_scale
  uv[:,1]*=r.resolution_x/r.resolution_y
  assert np.abs(uv).max()<.498,(code,suffix,np.abs(uv).max())
  start=time.monotonic()
  if not('skip'in args and path.is_file()):
   r.filepath=str(path)
   assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=sc.name)
  infoim=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),ortho_mm=round(cam.data.ortho_scale*1000),min_margin_ratio=float(.5-np.abs(uv).max()),camera=np.array(cam.matrix_world).round(9).tolist())
  data['images'][suffix]=infoim
  print('SAVED',code,suffix,'sec',round(time.monotonic()-start,2),'margin',round(infoim['min_margin_ratio'],2),flush=True)
 for a in angles:
  if 'test'in args and a not in (0,90,180):continue
  snap(a)
 sc.view_layers[0].material_override=gray
 for a in (0,90):snap(a,True)
 sc.view_layers[0].material_override=None
 if code=='D2' or (preview and code=='R2'):
  # Translate vertices without changing UVs, normals, connectivity or material slots.
  spacing=.115;step=rot@Vector((0.,-spacing,0.))
  tags={1:1,8:1,12:1,14:1,2:2,3:2,4:3,5:3,6:3,7:3,9:3,10:3,11:3,13:3,0:4}
  for n,ob in meshes.items():
   m=ob.data;g=np.full(len(m.vertices),-1,'i')
   if n=='Metal':
    attr=m.attributes['H21_part']
    for f in m.polygons:
     i=tags[attr.data[f.index].value]
     for v in f.vertices:
      assert g[v] in (-1,i)
      g[v]=i
   else:g[:]=0 if n=='Seat'else 4
   assert g.min()>=0
   for v in m.vertices:v.co+=step*(int(g[v.index])-2)
   m.update()
  data['exploded']=dict(step_mm=spacing*1000,metal_groups=tags,Seat=0,Pin=4)
  snap(-50,explode=True)
 C.window.scene=t;B.scenes.remove(sc)
for k in codes:case(k)
path=tmp/'parts-preview.json'if preview else D/'Audit/parts.json'
path.write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
print('COMPLETE',list(info['cases']))

