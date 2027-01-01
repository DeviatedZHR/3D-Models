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

game=p.parent/'基石少女-V42-游戏运行版.blend'
master=p.parent/'基石少女-V42-制作母版.blend'
def zero(s,c):
 c['lidRest']=0.
 c.id_properties_ui('lidRest').update(default=0.0,description='V42 • V34 审定中性弧。标准值 0，勿二次补偿')
 for d in bpy.data.shape_keys:
  if d.animation_data:
   for w in d.animation_data.drivers:
    exp=w.driver.expression
    if '.040*s' in exp and '.146*j' in exp:
     w.driver.expression=exp.replace('+.040*s','')
     print('driver',d.name,w.data_path,flush=True)
 step(s,c)
def save(path):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
def info(role):
 text=bpy.data.texts.new('00 · V42 上睑弧锁定')
 text.write('基石少女 · V42 · '+role+'。V34 终审中性弧。静息眼睑轻合归零，眨眼和视线归零时保持 V34 的弧形。微笑仅由表情形态驱动。继续保留 V40 动作、负系数 Fit、署名与限制。仅供本地个人研究。')
def pack(o):
 tex=p.parent/'Site/assets/FaceNeutral.png'
 if not tex.exists():print('Texture not yet built');return False
 img=bpy.data.images.load(str(tex),check_existing=False)
 img.name='V42 · FaceNeutral · web base';img.colorspace_settings.name='sRGB';img.pack();img.filepath='//Site/assets/FaceNeutral.png'
 mat=o[10].data.materials[0];nt=mat.node_tree
 node=nt.nodes.get('V42_FaceNeutral')or nt.nodes.new('ShaderNodeTexImage')
 node.label='V42 · FaceNeutral · sRGB · export only';node.name='V42_FaceNeutral'
 node.location=(min(x.location.x for x in nt.nodes)-370,0)
 node.image=img
 print('packed',tex.name,img.size[:])
 return True
def bake():
 s,o,c=read('*V40-制作母版.blend')
 zero(s,c)
 k=o[10].data.shape_keys.key_blocks
 assert abs(k['26 · 自然眨眼'].value)<1e-6 and abs(k['32 · V29 上睑弧与随动睫缘'].value-1)<1e-6
 print('master neutral',[(z.name,z.value)for z in k if '自然眨眼'in z.name or '上睑弧'in z.name],flush=True)
 info('制作母版')
 save(master)
 c.animation_data_clear()
 for n in (422,423):
  for m in o[n].modifiers:
   if m.type=='SUBSURF':m.levels=0
 shapes={}
 for key0,opt in cases():
  setctrl(s,c,opt)
  for i,obj in o.items():shapes[str(i)+key0]=world(obj)
 np.savez(p/'updated.npz',**shapes)
 return shapes
def gamebuild(shapes):
 s,o,c=read('*V40-游戏运行版.blend',True)
 zero(s,c)
 old=np.load(p/'source42.npz')
 ma=np.load(p/'mapping.npz')
 def remap(q,A):
  if q+'i'not in ma:return A
  return (A[ma[q+'i']]*ma[q+'w'][:,:,None]).sum(axis=1)
 for i,obj in o.items():
  q=str(i);sk=obj.data.shape_keys.key_blocks
  V=xyz(sk[0].data)
  assert np.max(abs(V-ma[q+'x']))<1e-6
  N=V+remap(q,shapes[q+'Base']-old[q+'Base'])
  print('base',i,float(np.max(abs(N-V)))*1000,flush=True)
  sk[0].data.foreach_set('co',np.ascontiguousarray(N,'f').ravel())
  obj.data.vertices.foreach_set('co',np.ascontiguousarray(N,'f').ravel())
  for k in list(sk)[1:]:
   if k.name.startswith('Fit_'):pt=xyz(k.data)-V
   else:
    label=raw[named.index(k.name)]
    pt=shapes[q+label]-shapes[q+'Base']
    if label=='half':pt-=.5*(shapes[q+'blink']-shapes[q+'Base'])
    if label=='closedJoy':pt-=shapes[q+'blink']+shapes[q+'joy']-2*shapes[q+'Base']
    pt=remap(q,pt)
   k.data.foreach_set('co',np.ascontiguousarray(N+pt,'f').ravel())
  obj.data.update();obj.data.shape_keys.update_tag()
 info('游戏运行版')
 step(s,c);pack(o);save(game)
if __name__=='__main__':
 if 'pack' in sys.argv:
  s,o,c=read(game.name,True,p.parent)
  assert pack(o)
  save(game)
 else:
  shapes=bake()
  gamebuild(shapes)

