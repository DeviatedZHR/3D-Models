from pathlib import Path
import bpy,json,sys,time,numpy as np
p=Path(__file__).resolve().parent
r=p.parents[1]
ids=[10,12,422,423]
nam={10:'S_actor_endminf_face_01_lod0',12:'轮廓 · 下颌描边',422:'眼睫 · 13 .R',423:'眼睫 · 13 .L'}
controls=['gazeX','gazeY','blink','smile','joy','surprise','puzzled','focus','aa','ee','oh']
raw=['gazeX','gazeY','left','down','blink','half','smile','joy','surprise','puzzled','focus','aa','ee','oh','closedJoy']
named=['LookRight','LookUp','LookLeft','LookDown','Blink','LidArc','Smile','Joy','Surprise','Doubt','Focus','Aa','Ee','Oh','HappyLid']
def read(glob,game=False,src=r):
 f=next(src.glob(glob))
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(t for t in bpy.data.scenes if t.name.startswith(('01','40')))
 s.frame_set(1)
 o={k:s.objects['Game_%04d'%k if game else nam[k]] for k in ids if ('Game_%04d'%k if game else nam[k]) in s.objects}
 return s,o,s.objects.get('37 · 表情与视线')
def xyz(data):
 a=np.empty(len(data)*3,'f');data.foreach_get('co',a);return a.reshape(-1,3)
def world(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:
  x=xyz(m.vertices);w=np.asarray(e.matrix_world,'f')
  return x@w[:3,:3].T+w[:3,3]
 finally:e.to_mesh_clear()
def step(s,c):
 if c:c.update_tag()
 s.frame_set(1);bpy.context.view_layer.update()
def setctrl(s,c,opts):
 for k in controls:c[k]=float(opts.get(k,0.))
 step(s,c)
def cases():
 for key in ['Base']+raw:
  opt={k:1.0 for k in controls if k==key or key=='closedJoy' and k in ['blink','joy']}
  if key=='left':opt['gazeX']=-1.
  if key=='down':opt['gazeY']=-1.
  if key=='half':opt['blink']=.5
  yield key,opt

edition=p/'Frames' if '--trial' in sys.argv else p.parent
game=edition/'基石少女-V47-游戏运行版.blend'
master=edition/'基石少女-V47-制作母版.blend'

from mathutils import Euler,Vector
import math,hashlib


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
 if isgame and key=='47game':
  img=o[10].data.materials[0].node_tree.nodes['V42_FaceNeutral'].image
  d['texture']=hashlib.sha256(img.packed_file.data).hexdigest()
  assert d['texture']==json.loads((p/'42game_check.json').read_text('utf8'))['texture']
 for i,ob in o.items():u[str(i)+'_base']=world(ob)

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
 np.savez_compressed(p/(key+'_samples.npz'),**u)
 (p/(key+'_check.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')

for name,pattern,isgame,loc in [('47game',game.name,True,edition),('47master',master.name,False,edition)]:
 s,o,c=read(pattern,isgame,loc)
 sample(name,s,o,c,isgame)
 print('checked',name,flush=True)


