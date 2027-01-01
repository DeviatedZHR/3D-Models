import bpy,sys,math,json,numpy as np,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];R=D.parent;B=bpy.data;C=bpy.context
S=R/'V52.1'
src=S/'Blender/V52.1-基石少女.blend'
dst=D/'Blender/V52.2-基石少女.blend'
tags={'S2':'V52.1  原版对照','F1':'F1  贴合修正','F2':'F2  自然塑形','F3':'F3  轮廓适配'}
layers={'coat':'完整服装','dress':'白裙单穿','gray':'量体灰模'}
order=['F2','F1','F3','S2']
names={k+'-'+part:f'{1+i*4+j:02d}  {tags[k]}  ·  {layers[part]}' for i,part in enumerate(layers) for j,k in enumerate(order)}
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

