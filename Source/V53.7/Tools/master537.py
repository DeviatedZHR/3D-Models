import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from case537 import *
from master535 import frame,annotate
import rig537
pout=R7/'Blender/基石少女-V53.7-前片与骨架.blend'
def gray(sc,graymat,shortmat):
 n=sc['trial'];gs=B.scenes.new('1'+n[-1]+'  '+n+' · 灰模')
 gs['trial']='G'+n;gs.world=sc.world
 gs.collection.objects.link(rigof(sc));oo=ids(sc)
 for o in sc.objects:
  if o.type in ['LIGHT','CAMERA']:gs.collection.objects.link(o)
 gs.camera=sc.camera
 for lab in (k.head+' 0972 0973').split():
  if lab not in oo:continue
  o=oo[lab].copy();o.name='灰模 '+n+' / '+lab;gs.collection.objects.link(o)
  for m in list(o.modifiers):
   if m.type=='MASK':o.modifiers.remove(m)
  for sl in o.material_slots:
   sl.link='OBJECT';sl.material=shortmat if lab=='0973' else graymat
 annotate(gs);activate(gs,0)
def make():
 t,orig=start()
 for old in list(B.scenes):
  if old!=t:B.scenes.remove(old)
 t['trial']='V0';t.name='00  V0 · V53.6-U1'
 gs=mat('537 · 柔灰',(.57,.61,.675));sh=mat('537 · 安全裤',(.262,.32,.405))
 new={'V0':t}
 for j,n in enumerate(('V2','V1','V3','K1','K2'),1):
  print('building',n,flush=True);sc,oo=clone(t,n);new[n]=sc;sc.name='0'+str(j)+'  '+sc.name+(' · K0' if n=='V2' else '')
  dress(sc,oo,'V2' if n[0]=='K' else n)
  activate(sc,0)
  if n[0]=='K':
   src=rig537.apply(sc,oo,n);src.hide_set(True);src.hide_render=True
   sc['source_info']='小刻 PMX 777 + 56 校准辅助骨，测试序列为本项目重定向。K1 不含角色独立衣摆动作。'
  if n=='V2':sc['alias']='K0'
  print(n,len(oo),len(oo['0940'].data.vertices),len(oo['Dress'].data.shape_keys.key_blocks),len(oo['0972'].data.vertices),flush=True)
 assert len({ids(o)['0940'].data for o in new.values()})==6
 for n,sc in new.items():
  if n[0]=='V':gray(sc,gs,sh)
  activate(sc,160 if n[0]=='K' else 171)
 for obj in B.objects:
  if 'copy537'in obj:del obj['copy537']
 for tx in list(B.texts):
  if 'V53.6' in tx.name and '审阅' in tx.name:B.texts.remove(tx)
 a=B.texts.new('00 · V53.7 使用说明')
 a.write("""基石少女 / V53.7 形体与动作试验
场景 00 为 V0，保留 V53.6-U1。01 为 V2 及骨架对照 K0。02 为 V1，03 为 V3。
04、05 为相同的 V2 裁片，对应 K1 小刻主链迁移、K2 主链与专属控制。10 至 13 为安全裤灰模。
F000 为 A 字，F171 自然垂臂。F037 举臂、F130 交臂、F140 迈步、F150 屈膝、F160 坐姿。
V2 及 V3 在原蓝衣前片加控制行，重排横弧。V3 额外改变人体局部。查看形态键 V53.7 与外衣控制点顶点组。
K1 与 K2 是重定向对照。小刻 PMX 原骨和校准骨控制现有变形骨。源骨架默认隐藏，需要查看可在大纲中打开对应源骨架的眼睛并开启叠加显示。
K1 刻意移除独立控制动作，可见裙摆穿插。K2 恢复这些动作。当前为项目测试动作，不包含游戏原生动画或发丝动力学。
保留内置的定位参考对象，不要作为渲染网格显示。V53.8 等待确认。""")
 activate(new['V2'],171);frame(new['V2']);C.view_layer.objects.active=ids(new['V2'])['0940'];bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 print('scenes',[(s.name,len(s.objects)) for s in B.scenes],flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(pout),compress=True,relative_remap=False)
if __name__=='__main__':make()
