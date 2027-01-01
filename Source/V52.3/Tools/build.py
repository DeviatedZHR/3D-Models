from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
args=sys.argv[sys.argv.index('--')+1:]
version=args[0]
assert sha(src)=='3fded6bd52ccfcd5a7f6f070f1e5b26d00faf81ec8bae584b4216c1f5872a764'
openfile(src)
record={'source':sha(src),'blender':bpy.app.version_string,'inputs':{},'scenes':{},'relax':{},'wings':{}}
def data(f):
 record['inputs'][f]=sha(D/f);return dict(np.load(D/f))
h=data('Hybrid/G0.npz')
prev=read(S/'Audit/build.json')
old={x:B.scenes[prev['scenes']['F2-'+x]]for x in ['coat','dress','gray']}
for sc in old.values():
 for ob in sc.objects:
  if ob.type=='MESH':ob['id523']=getid(ob)
F={getid(o):o for o in old['coat'].objects if o.type=='MESH'}
def clone(o,k,p=None):
 ob=o.copy();m=ob.data=o.data.copy();n=getid(o)
 ob.name=k+('_Game_'+n if n.isnumeric() else '_'+n);m.name=ob.name+' · mesh'
 ob['id523']=n
 if p is not None:
  p=p.astype('f');d=p-co(m.vertices)
  if m.shape_keys:
   for key in m.shape_keys.key_blocks:key.data.foreach_set('co',(co(key.data)+d).ravel())
   m.shape_keys.update_tag()
  m.vertices.foreach_set('co',p.ravel())
  attr=m.attributes.get('V43_CollarRest')
  if attr:attr.data.foreach_set('vector',p.ravel())
  m.update()
 return ob
base={'0972':clone(F['0972'],'G0',h['Body_p']),'Dress':clone(F['Dress'],'G0',h['Dress_p'])}
clay=clone(next(o for o in old['gray'].objects if o.type=='MESH' and getid(o)=='0972'),'ClayG0',h['Body_p'])
def register(key,orig,repl):
 sc=B.scenes.new(names[key]);sc['trial']=key;sc.world=orig.world;sc.render.fps=24
 cc=orig.camera.copy();cc.data=cc.data.copy();cc.name='镜头 · '+key;sc.collection.objects.link(cc);sc.camera=cc
 for col in orig.collection.children:
  c=B.collections.new(key+' / '+col.name)
  for o in col.objects:
   if o.type=='CAMERA':continue
   c.objects.link(repl.get(getid(o),o) if o.type=='MESH' else o)
  sc.collection.children.link(c)
 assert len(sc.objects)==len(orig.objects),(key,len(sc.objects),len(orig.objects))
 sc.frame_set(1);cam(sc,'high' if key[1:]in ['B85','B90','M']else '0')
 record['scenes'][key]=sc.name
 return sc
for k,layer,rep in [('F2','coat',{}),('G0','coat',base),('DF','dress',{}),('D0','dress',base),('CF','gray',{}),('C0','gray',{'0972':clay})]:register('A'+k,old[layer],rep)
if version!='base':
 from tailoring import satin,wing
 def route(group,key):
  count=0
  for i,o in group.items():
   for mod in o.modifiers:
    if mod.type=='NODES' and mod.name.startswith('50'):
     mod.node_group=mod.node_group.copy();mod.node_group.name=key+' / '+mod.node_group.name
     for nd in mod.node_group.nodes:
      for pin in nd.inputs:
       if pin.type=='OBJECT'and pin.default_value and 'Game_'in pin.default_value.name:
        dest=getid(pin.default_value);pin.default_value=group[dest];count+=1
  assert count==8,count
 bench=None
 for k in ('G1','G2','G3','M'):
  sn='G2' if k=='M'else k
  geo=data('Lapel/'+sn+'.npz')
  group={nm[-4:]:clone(F[nm[-4:]],k,p)for nm,p in geo.items() if nm.startswith('Game_')}
  route(group,k)
  if k!='M':satin(group['0937'],F['0937'])
  register('A'+k,old['coat'],dict(base,**group))
  if k=='G2':bench=group
 for name,scale in [('B90',.90),('B85',.85)]:
  p,meta=wing(F['0957'],scale);record['wings'][name]=meta
  rep=dict(base,**bench);rep['0957']=clone(F['0957'],name,p)
  register('A'+name,old['coat'],rep)

if 'relax'in args:
 sys.path.insert(0,str(D/'Relax'))
 import relax
 record['inputs']['Relax/relax.py']=sha(D/'Relax/relax.py')
 for k in codes:
  key='R'+k
  if 'few'in args and k not in ('F2','G2','G0','D0','C0'):continue
  sc=register(key,B.scenes[names['A'+k]],{})
  record['relax'][key]=relax.apply(sc)
  print('RELAX',key,flush=True)
for txt in list(B.texts):
 if txt.name.startswith('00 · V52.2'):B.texts.remove(txt)
t=B.texts.new('00 · V52.3 阅读说明')
t.write('切换场景检查静置姿态。01–12 为标准 A 姿态，13–24 为垂臂。每组依次为 F2 对照、G0 组合、G1–G3 翻领、G2 胸扣 90% 与 85%、G2 原材质、两组白裙与两组量体灰模。全装的默认胸扣均为原宽。F12 渲染。\nG0、G1、G2、G3 共用同一组合身体。垂臂带专用骨架和姿态修正，只对应静置第 1 帧。场景间共享部分网格及材质。继续修改请另存并对相应数据单用户化。原型 · 宁嗲我叫那路多。')
for sc in B.screens:
 for a in sc.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.overlay.show_overlays=False;space.shading.type='SOLID';space.shading.color_type='MATERIAL';space.region_3d.view_location=(0,0,.94);space.region_3d.view_distance=2.35

C.window.scene=B.scenes[names['AG2'if 'AG2'in record['scenes']else 'AG0']]
for sc in list(B.scenes):
 if sc.name not in record['scenes'].values():B.scenes.remove(sc)
C.view_layer.update()
file=dst if version=='final' else D/'Temp'/(version+'.blend')
if version=='final':assert not file.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
record['sha256']=sha(file);savejson(D/('Audit/build.json' if version=='final' else 'Temp/'+version+'.json'),record)
print('BUILT',version,len(B.scenes),flush=True)
