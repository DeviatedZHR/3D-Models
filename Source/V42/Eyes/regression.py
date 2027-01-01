from pathlib import Path
import bpy,numpy as np,json,hashlib,sys,math
from mathutils import Vector,Euler
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from build42 import *
def render(s,key,angle=0):
 outdir=p/'Frames';outdir.mkdir(exist_ok=True)
 out=outdir/(key+'.png')
 if out.exists():return
 C=bpy.data.objects.new('Eye check',bpy.data.cameras.new('Lock camera'));s.collection.objects.link(C);s.camera=C
 C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12;C.data.ortho_scale=.191
 s.render.resolution_x=990;s.render.resolution_y=440
 R=Euler((math.pi/2,0,math.radians(angle))).to_matrix();C.matrix_world=R.to_4x4()
 C.location=Vector((0,-.055,1.51))+R@Vector((0,0,2.7))
 for k,v in [('resolution_percentage',100),('film_transparent',True),('use_compositing',False),('use_sequencer',False),('use_motion_blur',False),('use_border',False),('use_crop_to_border',False)]:setattr(s.render,k,v)
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
 s.render.engine='CYCLES'
 cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='CUDA';cp.refresh_devices()
 for dv in cp.devices:dv.use=dv.type=='CUDA'
 s.cycles.device='GPU' if any(dv.use for dv in cp.devices)else'CPU'
 s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=12;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
 s.render.filepath=str(out);bpy.ops.render.render(write_still=True)
def sample(key,s,o,c,isgame):
 u={};d={}
 if c:d['controls']={n:float(c[n])for n in ['lidRest']+controls};d['default']=c.id_properties_ui('lidRest').as_dict().get('default')
 if not isgame:
  ks=o[10].data.shape_keys.key_blocks
  d['blink']=ks['26 · 自然眨眼'].value
  d['arc']=ks['32 · V29 上睑弧与随动睫缘'].value
 for i,ob in o.items():
  e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
  d[str(i)]={'geometry':len(m.vertices),'materials':{str(j):k.name for j,k in enumerate(m.materials)}}
  u[str(i)+'faces']=np.array([(*t.vertices[:],t.material_index)for t in m.loop_triangles],dtype='i')
  print('layers',key,i,[(j,min(v),max(v),len(v))for j in range(len(m.materials))if len(v:={a for t in m.loop_triangles if t.material_index==j for a in t.vertices})],flush=True)
  e.to_mesh_clear()
 if isgame and key=='42game':
  img=o[10].data.materials[0].node_tree.nodes['V42_FaceNeutral'].image
  d['texture']=hashlib.sha256(img.packed_file.data).hexdigest()
  assert d['texture']==hashlib.sha256((p.parent/'Site/assets/FaceNeutral.png').read_bytes()).hexdigest()
 for i,ob in o.items():u[str(i)+'_base']=world(ob)
 if 'paint' in sys.argv:
  render(s,key);render(s,key+'_left',-37)
 if isgame:
  for i,ob in o.items():
   q=ob.data.shape_keys
   for b in q.key_blocks:
    if b.name.startswith('Fit'):u[b.name]=xyz(b.data)-xyz(q.key_blocks[0].data)
   q.animation_data_clear()
 if c:c.animation_data_clear()
 if key=='V34':
  np.savez_compressed(p/(key+'_samples.npz'),**u)
  (p/(key+'_check.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
  return
 cases0=[(str(j),{'blink':j*.125})for j in range(9)]+[('open',{}),('smile',{'smile':.5}),('happy',{'joy':1.,'blink':1.}),('sky',{'gazeY':1}),('side',{'gazeX':.7}),('down',{'gazeY':-1})]
 for name,args in cases0:
  if isgame:
   b=args.get('blink',0.);j=args.get('joy',0.)
   vals={'Blink':b,'LidArc':1-abs(2*b-1),'HappyLid':b*j,'Joy':j,'Smile':args.get('smile',0.),'LookRight':args.get('gazeX',0.),'LookUp':max(0.,args.get('gazeY',0.)),'LookDown':max(0.,-args.get('gazeY',0.))}
   for i,obj in o.items():
    for b0 in list(obj.data.shape_keys.key_blocks)[1:]:b0.value=vals.get(b0.name,0)
   step(s,c)
  else:setctrl(s,c,args)
  for i,ob in o.items():u[str(i)+'_'+name]=world(ob)
  if 'paint' in sys.argv and key.startswith('42') and name in ('4','8','smile','happy'):render(s,key+'_'+name)
 np.savez_compressed(p/(key+'_samples.npz'),**u)
 (p/(key+'_check.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
for name,pattern,isgame,loc in [('42game',game.name,True,p.parent),('40game','*V40-游戏运行版.blend',True,r),('V34','*v34-*.blend',False,r),('42master',master.name,False,p.parent),('40master','*V40-制作母版.blend',False,r)]:
 if '--archived' in sys.argv and not name.startswith('42'):continue
 s,o,c=read(pattern,isgame,loc)
 sample(name,s,o,c,isgame)
 print('checked',name,flush=True)

