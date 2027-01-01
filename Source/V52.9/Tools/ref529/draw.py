import bpy,sys,math,mathutils,numpy as np
from pathlib import Path
T=Path(__file__).resolve().parent; D=T.parents[1]/'Temp/ref'
args=sys.argv[sys.argv.index('--')+1:]
B=bpy.data;C=bpy.context
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=C.scene;sc.frame_set(1);sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=True;sc.cycles.samples=4;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1
sc.render.use_persistent_data=True;sc.render.use_compositing=False;sc.render.use_sequencer=False
sc.render.resolution_percentage=100;sc.render.film_transparent=True
sc.render.image_settings.file_format='WEBP';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.quality=95
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
world=B.worlds.new('Studio');sc.world=world;world.use_nodes=True
n=world.node_tree.nodes['Background'];n.inputs[0].default_value=(.60,.69,.79,1);n.inputs[1].default_value=.9
cam=B.cameras.new('Ortho');ca=B.objects.new('Lens',cam);sc.collection.objects.link(ca);sc.camera=ca;cam.type='ORTHO'
for i,(p,s,w) in enumerate([((-.8,-1.1,2.8),1.2,43),((1.1,-.85,1.55),1.4,23),((0.,.9,2.1),1.,42)]):
 l=B.lights.new('soft'+str(i),'AREA');li=B.objects.new('light'+str(i),l);sc.collection.objects.link(li);l.energy=w;l.shape='DISK';l.size=s
 li.location=p;li.rotation_euler=(mathutils.Vector((0,0,1.45))-li.location).to_track_quat('-Z','Y').to_euler()
mats=[]
for col in [(0.69,.57,.51),(.19,.24,.32),(.075,.133,.23),(.96,.235,.035),(.045,.51,.49),(.22,.14,.36),(.015,.027,.055),(.56,.63,.70)]:
 ma=B.materials.new('tone');ma.use_nodes=True;s=ma.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=(*col,1.);s.inputs['Roughness'].default_value=.64
 mats.append(ma)
for k in 'DX':
 d=dict(np.load(D/f'{k}.npz'));se=dict(np.load(D/f'{k}seq.npz'));f=d['f'];bi=d['ids'][np.arange(len(d['p'])),d['ws'].argmax(1)];mm=d['part'][f[:,0]];names=d['n']
 bands=np.full(len(f),2);bands[mm==9]=0;bands[mm==0]=0;bands[(mm>=1)&(mm<=6)]=6;bands[mm==(3 if k=="D" else 2)]=7;bands[(mm==7)|(mm==8)|(mm==14)]=1
 g=[85] if k=='D' else [83,85]
 # colour PMX face triangles rigidly influenced by the equipment
 bands[np.all(np.isin(bi[f],g),axis=1)]=3
 if k=='X':bands[np.all(np.isin(bi[f],[82,84]),axis=1)]=4
 keep=(mm!=4)&(mm!=8);f=f[keep];bands=bands[keep];me=B.meshes.new('static');ob=B.objects.new('model',me);sc.collection.objects.link(ob)
 me.from_pydata((se['v'][0]*.001).tolist(),[],f.tolist())
 for ma in mats:me.materials.append(ma)
 me.polygons.foreach_set('material_index',bands.astype('i'));me.polygons.foreach_set('use_smooth',np.ones(len(f),'?'));me.update()
 for j,frame in enumerate(se['f']):
  if 'quick'in args and frame not in (13,37):continue
  me.vertices.foreach_set('co',(se['v'][j]*.001).astype('f').ravel());me.update()
  for label,a in [('f',0),('s',-46)]:
   if label=='s' and frame not in [1,13,25,37,49,61,73,85,97,109]:continue
   an=math.radians(a)
   ca.location=mathutils.Vector((0.,0.,.94))+mathutils.Vector((math.sin(an),-math.cos(an),0))*4;ca.rotation_euler=(math.pi/2,0,an)
   sc.render.resolution_x=440;sc.render.resolution_y=600;cam.ortho_scale=2.05
   sc.render.filepath=str(D/f'{k}-{frame:03d}-{label}{"-test" if "quick" in args else ""}.webp')
   C.view_layer.update();bpy.ops.render.render(write_still=True)
 B.objects.remove(ob,do_unlink=True)
