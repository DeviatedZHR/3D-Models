import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
import fit,check
assert sha(src)==check.SOURCE
stamp=args[0];pick=next((n for n in args if n in fit.SCALE),'K3')
load(src)
origin={s['trial']:s for s in B.scenes}
out={};meta=dict(source=sha(src),scenes={},pick=pick,scales=fit.SCALE,seats={},blender=bpy.app.version_string)
def trial(pose,h):
 k=pose+h;p=int(h[1]) if h.startswith('P')else 0;s=fit.SCALE[pick if p else h]
 old=origin[pose+'H0'];base=origin[pose+'H21']
 sc=B.scenes.new(k);sc.world=base.world;sc.render.fps=24;sc['trial']=k
 arm=next(o for o in base.objects if o.type=='ARMATURE')
 repl={};extras=B.collections.new('◆ '+k+' / 胸扣 · 织带 · 固定件');sc.collection.children.link(extras)
 for col in [base.collection,*base.collection.children]:
  dest=B.collections.new(k+' / '+col.name.split('/')[-1]);sc.collection.children.link(dest)
  for o in col.objects:
   n=get(o);ob=o;other=False
   if o.type=='CAMERA':
    ob=o.copy();ob.data=o.data.copy();sc.camera=ob
   elif n in {'Metal','0948','0949','0950'}:
    root=piece(old,n) if n!='Metal' else piece(origin['RH21'],'Metal')
    ob=root.copy();ob.data=root.data.copy();ob.name=k+' · '+n;ob.data.name=k+' / '+n
    for md in ob.modifiers:
     if md.type=='ARMATURE':md.object=arm
    if n=='Metal':fit.metal(ob,s,p,pose)
    else:fit.silk(ob,s,p)
    other=True
   elif p>=2 and n in {'0972','Dress','0937','0940','0974','0943','0938','0939'}:
    ob=o.copy();ob.name=k+' / '+n
    if n not in ('0974','0943','0938','0939'):
     ob.data=o.data.copy();ob.data.name=k+' / '+n;fit.shape(ob,p)
    repl[o]=ob
   (extras if other else dest).objects.link(ob)
 for ob in repl.values():
  for md in ob.modifiers:
   if md.type=='NODES'and md.node_group and md.name.startswith('50'):
    md.node_group=md.node_group.copy()
    for nd in md.node_group.nodes:
     for pin in nd.inputs:
      if pin.type=='OBJECT' and pin.default_value in repl:pin.default_value=repl[pin.default_value]
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 ob,stats=fit.make_seat(sc,arm,k,p);extras.objects.link(ob);meta['seats'][k]=stats
 C.view_layer.update()
 md=check.meshdata(sc);c=check.contacts(md,{'Metal','Seat'})
 if c['hits']:
  print(k,stats,'HITS',c['hits'],flush=True)
  for key,val in c['examples'].items():print(key,val[:2],flush=True)
 else:print(k,'clear',stats,flush=True)
 dump(D/'Temp'/(stamp+'-'+k+'.json'),c)
 return sc
lst=['H0','H21','K1','K2','K3','P1','P2','P3']
for pose in ('R' if 'mini'in args else 'RAU'):
 for h in lst:
  if 'ks'in args and h.startswith('P'):continue
  if 'ps'in args and h.startswith('K'):continue
  k=pose+h;sc=origin[k] if h.startswith('H') else trial(pose,h)
  idx='RAU'.index(pose)*8+lst.index(h)+1
  name=['H0 原版','H2.1 上版','K1 · 90%','K2 · 86%','K3 · 82%','P1 支撑','P2 柔弧','P3 牵褶'][lst.index(h)]
  sc.name=f'{idx:02}  '+dict(R='垂臂',A='A 字',U='举臂')[pose]+' / '+name
  out[k]=sc;sc.frame_set(1);camera(sc,'front');meta['scenes'][k]=sc.name
C.window.scene=out.get('RP3',out.get('R'+pick,out['RH0']))
for sc in list(B.scenes):
 if sc not in out.values():B.scenes.remove(sc)
for t in list(B.texts):
 if t.name.startswith('00 · V52.5'):B.texts.remove(t)
t=B.texts.new('00 · V52.6 胸扣试衣室')
t.write('基石少女 V52.6  /  第 1 帧审阅　　F12 渲染\n01–08 垂臂，09–16 标准 A 字，17–24 举臂。每组 H0、H2.1、K1、K2、K3、P1、P2、P3。三种尺寸为原翼宽 90%、86%、82%。\nP 组共用 '+pick+' 的主翼宽。P1 调整扣背曲率与承托，P2 继续调整局部身形与衣层，P3 再加固定处的牵拉和褶皱。静态候选，不含动力学解算。\n各场景共用部分数据，请先另存并按需单用户化。原型 · 宁嗲我叫那路多。')
C.view_layer.update()
if 'nosave'not in args:
 final=stamp=='final';path=dst if final else D/'Temp'/(stamp+'.blend')
 if final:assert not path.exists() and len(out)==24
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
 meta['sha256']=sha(path);meta['inputs']={k:sha(D/'Tools'/k)for k in ('fit.py','make.py','rig.py')}
 dump(D/('Audit/build.json' if final else 'Temp/'+stamp+'.json'),meta)
if 'proof'in args:
 for k in ['RK3','RP3','RK2','RK1']:
  if k in out:render(out[k],k,'front',True)
