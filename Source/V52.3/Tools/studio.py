import bpy,sys,math,json,numpy as np,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];R=D.parent;B=bpy.data;C=bpy.context
S=R/'V52.2'
src=S/'Blender/V52.2-基石少女.blend'
dst=D/'Blender/V52.3-基石少女.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def openfile(p):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 C.preferences.filepaths.save_version=0
 C.scene.frame_set(1);C.view_layer.update()
def savejson(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
def gam(i):return f'Game_{i:04d}'
def co(seq):
 x=np.zeros((len(seq),3),'f');seq.foreach_get('co',x.ravel());return x
def cam(sc,a,preview=False):
 sc.render.engine='CYCLES'
 sc.cycles.device='CPU';sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True
 sc.cycles.samples=4 if preview else (6 if a in specials else 5)
 sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.transparent_max_bounces=5
 sc.render.use_persistent_data=True;sc.render.use_compositing=False;sc.render.use_sequencer=False
 sc.render.resolution_percentage=100;sc.render.film_transparent=True
 sc.render.image_settings.file_format='WEBP';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.quality=96
 sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
 cc=sc.camera
 if a in specials:angle,pitch,z,size=specials[a];w,h=920,768
 else:angle,pitch,z,size=float(a),0,.876,1.86;w,h=816,1116
 if preview:w,h=round(w*.78),round(h*.78)
 sc.render.resolution_x=w;sc.render.resolution_y=h;cc.data.type='ORTHO';cc.data.ortho_scale=size
 y=math.radians(angle);p=math.radians(pitch)
 ox=Vector((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)))
 cc.location=Vector((0,0,z))+ox*8;cc.rotation_euler=(math.pi/2-p,0,y)
 sc.render.filepath='//../Review/'
specials={'high':(8,22,1.365,.61),'front':(0,0,1.314,.56),'side':(90,0,1.292,.50),'back':(158,9,1.32,.53)}
angles=['0','35','90','135','180','-135','-90','-35']



titles={'F2':'V52.2 F2 · 对照','G0':'组合体态 · 旧领','G1':'轻薄修正','G2':'视频还原','G3':'轻盈强化','B90':'G2 · 胸扣 90%','B85':'G2 · 胸扣 85%','M':'G2 · 原材质','DF':'F2 · 白裙','D0':'G0 · 白裙','CF':'F2 · 灰模','C0':'G0 · 灰模'}
codes=list(titles)
names={pose+k:f'{1+codes.index(k)+12*j:02d}  {pose}  /  {k}   {title}'for j,pose in enumerate("AR") for k,title in titles.items()}
specials.update({'fit':(0,10,1.35,.465),'tree':(-17,31,1.346,.492),'lapel':(-22,18,1.345,.426),'clasp':(0,7,1.328,.324)})
def getid(o):
 if 'id523'in o:return o['id523']
 if 'Game_'in o.name:return o.name[-4:]
 if o.name.endswith('_Clay'):return '0972'
 if o.name.endswith('_Dress'):return 'Dress'
 return o.name.replace('V521_','')
def meshdata(sc):
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 dg=C.evaluated_depsgraph_get();ans={}
 for o in sc.objects:
  if o.type!='MESH':continue
  n=getid(o);e=o.evaluated_get(dg);m=e.data;w=np.asarray(e.matrix_world)
  q=co(m.vertices).astype(float)@w[:3,:3].T+w[:3,3]
  m.calc_loop_triangles();f=np.zeros((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
  assert n not in ans,(sc.name,o.name,n)
  ans[n]=q,f
 return ans
