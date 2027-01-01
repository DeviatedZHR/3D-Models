"""Independent V52.7 candidates from V52.6, Blender background job."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
import links,validate as test,sculpt as S
from mathutils import Matrix
assert sha(src)=='43e0e411f272efa87b06eb21108c3d36c8ebbff4158e5b6dc52c6f7125717417'
stamp=args[0];final=stamp=='final';pick=int(args[1][1]);doall='alloy'in args or final
if doall:import alloy
load(src)
origin={s['trial']:s for s in B.scenes}
out={};meta=dict(source=sha(src),scenes={},pick='Q'+str(pick),blender=bpy.app.version_string,Q=S.Q,R=S.R,log={})
names={'H0':'H0 原版','H21':'H2.1 旧版','K3':'K3 尺寸','P2':'P2 对照','Q1':'Q1 结构收紧','Q2':'Q2 自然承托','Q3':'Q3 饱满承托','R1':'R1 圆环','R2':'R2 圆角菱形','R3':'R3 圆角方环'}
def clone(base,k,pose=False):
 sc=B.scenes.new(k);sc.world=base.world;sc.render.fps=24;sc['trial']=k
 repl={};arm=next(o for o in base.objects if o.type=='ARMATURE')
 for col in [base.collection,*base.collection.children]:
  dest=B.collections.new(k+' / '+col.name.split('/')[-1]);sc.collection.children.link(dest)
  for o in col.objects:
   n=get(o);ob=o
   if o.type=='CAMERA':
    ob=o.copy();ob.data=o.data.copy();sc.camera=ob
   elif (pose and o.type in {'MESH','ARMATURE'}) or (not pose and n in {'Metal','Seat','0948','0949','0950','0972','Dress','0937','0940','0974','0943','0938','0939'}):
    ob=o.copy();ob.name=k+' / '+(n or o.name)
    if (not pose and n not in ('0974','0943','0938','0939')) or ob.type=='ARMATURE':
     ob.data=o.data.copy();ob.data.name=ob.name
    repl[o]=ob
   dest.objects.link(ob)
 for o,ob in repl.items():
  if o.parent in repl:ob.parent=repl[o.parent]
  for md in ob.modifiers:
   if md.type=='ARMATURE'and md.object in repl:md.object=repl[md.object]
   if md.type=='NODES'and md.node_group and md.name.startswith('50'):
    md.node_group=md.node_group.copy()
    for nd in md.node_group.nodes:
     for pin in nd.inputs:
      if pin.type=='OBJECT' and pin.default_value in repl:pin.default_value=repl[pin.default_value]
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 if pose:
  rig=repl[arm];rig.animation_data_clear()
  for n,angle in [('DEF-Spine',5.),('DEF-RibCage',3.),('DEF-Chest',2.),('DEF-Neck',-4.)]:
   b=rig.pose.bones[n];L=b.bone.matrix_local.to_3x3().normalized()
   b.rotation_mode='QUATERNION';b.rotation_quaternion=(L.transposed()@Matrix.Rotation(math.radians(angle),3,'X')@L@b.rotation_quaternion.to_matrix()).to_quaternion()
  C.view_layer.update()
 return sc
def trial(pose,h):
 k=pose+h;log=meta['log'][k]={}
 if pose=='B':
  sc=clone(out['R'+h],k,True)
 else:
  sc=clone(origin[pose+'P2'],k)
  idx=pick if h[0]=='R' else int(h[1]);r=int(h[1]) if h[0]=='R' else 0
  for n in ['0972','Dress','0937','0940']:log[n]=S.body(piece(sc,n),idx)
  metal=piece(sc,'Metal')
  S.form(metal,r)
  for n in ['Metal','Seat','0948','0949','0950']:S.shift(piece(sc,n),idx)
  S.seats(sc,origin[pose+'P2'])
  if k=='RR2'and 'trace'in args:S.checkpin(sc)
  if doall:log['uv']=alloy.finish(metal,k)
  if r and hasattr(S,'pendant'): S.pendant(sc,k,idx)
  C.view_layer.update()
 test.inspect_links(sc)
 log['joints']=links.joints(sc)
 if not min(log['joints'].values()): print('OPEN',k,log['joints'],flush=True)
 md=test.meshdata(sc);c=test.contacts(md,{'Metal','Seat','Pin'})
 log['contacts']=c;log['panels']=test.panels(md)
 print(k,'hits',c['hits'],'panels',{n:len(v) for n,v in log['panels'].items()},flush=True)
 for n,ex in c['examples'].items():print('  ',n,ex[:2],flush=True)
 return sc
order=list(names)
for pose in ('R' if 'mini' in args else 'RAUB'):
 for h in order:
  if pose=='B' and h in ('H0','H21','K3'):continue
  if 'qonly'in args and h.startswith('R'):continue
  k=pose+h
  sc=origin[k] if k in origin else trial(pose,h)
  sc.name=f'{len(out)+1:02} '+dict(R='垂臂',A='A 字',U='举臂',B='前倾')[pose]+' / '+names[h]
  out[k]=sc;sc.frame_set(1);camera(sc,'front');meta['scenes'][k]=sc.name
C.window.scene=out.get('RR2',out['RQ'+str(pick)])
for sc in list(B.scenes):
 if sc not in out.values():B.scenes.remove(sc)
for t in list(B.texts):
 if t.name.startswith('00 · V52.6'):B.texts.remove(t)
t=B.texts.new('00 · V52.7 胸扣与衣层')
t.write('基石少女  /  V52.7　　第 1 帧为审阅姿态。F12 查看材质。\n01–10 自然垂臂，11–20 标准 A 字，21–30 举臂，31–37 轻前倾。\nH0、H2.1、K3、P2 保留对照。Q1–3 分别为结构收紧、自然承托与饱满承托。R1–3 基于 Q'+str(pick)+'，依次比较圆、圆角菱形、圆角方形。\n候选非正式运行模型。场景间存在共用物体、网格与材质。编辑前请另存并按需单用户化。\n原型 · 宁嗲我叫那路多。')
C.view_layer.update()
path=dst if final else D/'Temp'/(stamp+'.blend')
if 'nosave'not in args:
 if final:assert not path.exists() and len(out)==37
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
 meta['sha256']=sha(path)
dump(D/('Audit/build.json' if final else 'Temp/'+stamp+'.json'),meta)
if 'proof'in args:
 for k in ['RQ1','RQ2','RQ3']:
  for a in ['r90','front']:render(out[k],k,a,True)

