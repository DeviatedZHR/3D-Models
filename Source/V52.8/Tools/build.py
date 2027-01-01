import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
import links,validate as test,forge
from mathutils.bvhtree import BVHTree
assert sha(src)=='7a95e317038bc18f4c635e41ecfdce848d5ff452374f586a7428294c6f27675e'
stamp=args[0];final=stamp=='final';pick=int(args[1][1])
load(src)
origin={s['trial']:s for s in B.scenes}
out={};meta=dict(source=sha(src),scenes={},pick='C'+str(pick),blender=bpy.app.version_string,curves=forge.CURVES,relief=forge.RELIEF,log={})
names={'H0':'H0 原版','R2':'R2 圆角菱形','C1':'C1 原版倾角','C2':'C2 自然浅弧','C3':'C3 低曲率','D1':'D1 轻度增厚','D2':'D2 原版比例','D3':'D3 加强浮雕'}
def parts(o):
 me=o.data;me.calc_loop_triangles();v=[tuple(v.co)for v in me.vertices]
 group=[[]for _ in range(15)]
 tags=me.attributes['H21_part'].data
 for f in me.loop_triangles:group[tags[f.polygon_index].value].append(tuple(f.vertices))
 trees=[BVHTree.FromPolygons(v,f,all_triangles=True) for f in group]
 return {f'{i}/{j}':len(hits) for i in range(15) for j in range(i+1,15) if (hits:=trees[i].overlap(trees[j]))}
def trial(base,k,ci,di):
 sc=B.scenes.new(k);sc.world=base.world;sc.render.fps=24;sc['trial']=k
 for col in [base.collection,*base.collection.children]:
  dest=B.collections.new(k+' / '+col.name.split('/')[-1]);sc.collection.children.link(dest)
  for o in col.objects:
   ob=o
   if o.type=='CAMERA':
    ob=o.copy();ob.data=o.data.copy();sc.camera=ob
   elif get(o)=='Metal':
    ob=o.copy();ob.data=o.data.copy();ob.name=k+' / 胸扣';ob.data.name=ob.name
    log=meta['log'][k]=forge.dress(ob,ci,di)
    if k[0]in 'RU':log['parts']=parts(ob)
   dest.objects.link(ob)
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 log['joints']=links.joints(sc)
 md=test.meshdata(sc);c=test.contacts(md,{'Metal','Seat','Pin'})
 log['contacts']=c;log['panels']=test.panels(md)
 print(k,'hits',c['hits'],'open',[n for n,v in log['joints'].items()if not v],flush=True)
 for n,ex in c['examples'].items():print('  ',n,ex[:2],flush=True)
 return sc
for pose in ('R' if 'mini' in args else 'RAUB'):
 for h in names:
  if pose=='B' and h=='H0':continue
  if 'curveonly'in args and h.startswith('D'):continue
  k=pose+h
  if k in origin:
   sc=origin[k]
   if k=='RR2':meta['reference_links']=parts(piece(sc,'Metal'))
  else:sc=trial(origin[pose+'R2'],k,pick if h[0]=='D'else int(h[1]),int(h[1]) if h[0]=='D'else 0)
  sc.name=f'{len(out)+1:02} '+dict(R='垂臂',A='A 字',U='举臂',B='前倾')[pose]+' / '+names[h]
  out[k]=sc;sc.frame_set(1);camera(sc,'front');meta['scenes'][k]=sc.name
C.window.scene=out.get('RD2',out['RC'+str(pick)])
for sc in list(B.scenes):
 if sc not in out.values():B.scenes.remove(sc)
for t in list(B.texts):
 if t.name.startswith('00 · V52.7'):B.texts.remove(t)
t=B.texts.new('00 · V52.8 金属胸扣')
t.write('基石少女  /  V52.8　　第 1 帧。F12 查看材质。\n01–08 自然垂臂，09–16 标准 A 字，17–24 举臂，25–31 前倾。\n每组 H0、R2、C1、C2、C3、D1、D2、D3。前倾组无 H0。D 组使用 C'+str(pick)+' 的弧度。\n仅胸扣金属件为各方案独立网格。场景之间共用其余资产，修改前请另存并按需设为单用户。\n原型 · 宁嗲我叫那路多。')
C.view_layer.update()
path=dst if final else D/'Temp'/(stamp+'.blend')
if 'nosave'not in args:
 if final:
  assert not path.exists() and len(out)==31
  assert all(not v['contacts']['hits'] and min(v['joints'].values())>0 for v in meta['log'].values())
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
 meta['sha256']=sha(path)
dump(D/('Audit/build.json' if final else 'Temp/'+stamp+'.json'),meta)
