import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
from master535 import frame,annotate
def inspect(sc,label,gray,short):
 ss=B.scenes.new(label);ss['trial']='G'+sc['trial'][0];ss.world=sc.world
 ss.collection.objects.link(rigof(sc));oo=ids(sc)
 for o in sc.objects:
  if o.type in ['LIGHT','CAMERA']:ss.collection.objects.link(o)
 ss.camera=sc.camera
 for n in (k.head+' 0972 0973').split():
  if n not in oo:continue
  a=oo[n].copy();a.name='灰模 '+sc['trial']+' / '+n;ss.collection.objects.link(a)
  for m in list(a.modifiers):
   if m.type=='MASK':a.modifiers.remove(m)
  for sl in a.material_slots:
   sl.link='OBJECT';sl.material=short if n=='0973' else gray
 annotate(ss);activate(ss,0)
 return ss
if __name__=='__main__':
 sc,t,oo=start();modify(sc,oo,True)
 gray=mat('536 · 哑灰',(.57,.61,.675));short=mat('536 · 裤片',(.262,.32,.405))
 inspect(sc,'03  V53.6 · U1  灰模',gray,short);inspect(t,'04  V53.5 · T1  灰模',gray,short)
 for ob in oo.values():
  if ob.type=='MESH' and any(m.type=='WELD' for m in ob.modifiers):track(ob)
 sc.timeline_markers.new('起身 · 手背与下摆',frame=163)
 info=B.texts.new('00 · V53.6 审阅')
 info.write("""基石少女 | V53.6 · U1
场景 01 为本次穿衣候选，02 保留 V53.5 · T1。03 和 04 用相同的哑灰材质，完整保留足部和安全裤。
第 0 帧查看 A 字参考帧，171 查看自然垂臂。F001–170 可连续播放。建议停在 30、37、130、140、160、163 帧检查翻领、肘腋和裙摆。
0972 延用 V53.4 的拓扑。胸、髋、腿微调保留原有顶点顺序。0973 重新分配安全裤权重。鞋内可逆遮罩沿用前版。
补强区只使用极小阈值焊合重合接缝。布线检查请区分基础网格与修改器求值后的网格。形态键『V53.6 · 重配裁片』保留衣物偏移。
01/02 与各自灰模共用骨架。通过材质预览核对面部。V54 尚未开始。""")
 for d in list(B.texts):
  if 'V53.5' in d.name and '阅读' in d.name:B.texts.remove(d)
 activate(t,171);activate(sc,171);frame(sc)
 C.view_layer.objects.active=oo['0972'];bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 print('archive',[(a.name,a.get('trial'),len(a.objects))for a in B.scenes],[(i.name,i.filepath[:24])for i in B.images if i.source=='FILE' and not i.packed_file][:5])
 bpy.ops.wm.save_as_mainfile(filepath=str(P6),compress=True,relative_remap=False)
