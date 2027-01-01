from pathlib import Path
import sys,shutil,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base5310 import *
from master538 import gray,frame
import coat5310,knee5310,toe5310
def update(sc,oo,src):
 activate(sc,0)
 import kneePlus5310,arm5310
 knee5310.apply(sc,oo,src)
 kneePlus5310.apply(sc,oo,src)
 toe5310.apply(sc,oo,src)
 coat5310.apply(sc,oo,src)
 arm5310.apply(sc,oo,src)
 activate(sc,0)
def build():
 base,oo0,src0=original()
 nm=base.name
 for s in list(B.scenes):
  if s!=base:B.scenes.remove(s)
 for tx in list(B.texts):
  if '使用说明'in tx.name:B.texts.remove(tx)
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 base.name='00  W2 · V53.9 对照'
 with tempfile.TemporaryDirectory(dir=U10) as tmp:
  copy=Path(tmp)/"W2.blend";shutil.copyfile(p9,copy)
  with B.libraries.load(str(copy),link=False)as (a,b):b.scenes=[nm]
 s=b.scenes[0];activate(s,0);oo=ids(s);src=srcarm(s)
 assert src!=src0 and not any(o.data==oo0[n].data for n,o in oo.items())
 s.name='01  X1 · 衣层与关节';s['trial']='X1'
 update(s,oo,src)
 graymat=mat('5310 · 柔灰',(.57,.61,.675));sh=mat('5310 · 安全裤',(.262,.32,.405))
 for sc in (base,s):
  gray(sc,graymat,sh);activate(sc,171);frame(sc)
  for obj in sc.objects:
   if obj.get('surface53') or obj==srcarm(sc):obj.hide_set(True)
  print(sc.name,len(sc.objects),flush=True)
 for sc in list(B.scenes):
  if sc.get('trial')=='GW2':sc.name='11  W2 · 人体灰模'
  if sc.get('trial')=='GX1':sc.name='12  X1 · 人体灰模'
 tx=B.texts.new('00 · V53.10 使用说明')
 tx.write("""基石少女    V53.10  /  W2 与 X1
00 W2 保留 V53.9 的静态网格、绑定与动作。01 X1 为本轮候选，11 和 12 是对应灰模。
F000 初始，F013 平举，F037 举臂，F085 挥手，F130 交臂，F140 迈步，F150 半蹲，F160 坐姿，F163 起身，F171 站立。
白色内搭 Dress 和蓝色外衣 0940 的最后一个几何节点修改器按下层表面的距离修正贴合程度。
膝窝、袜筒在 V53.9 蒙皮过渡上调节，用小刻腿部驱动。前掌与鞋头跟随 DEF-Toes。
调整了上臂的 122 个顶点，深屈时膝后按屈膝角度逐渐收回。\n沿用 W2 的既有项目动作，不含游戏原生动画。左右脚趾另有独立驱动测试，原轨道不含专门踮脚动作。
新旧姿态可用同一帧比较。骨骼显示请开启叠加，并在大纲视图打开相关骨架。""")
 activate(s,171);C.view_layer.objects.active=oo['0940'];bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 print('images',[(i.name,len(i.packed_files))for i in B.images if i.source=='FILE' and not i.packed_file and i.users][:8])
 bpy.ops.wm.save_as_mainfile(filepath=str(p10),compress=True,relative_remap=False)
if __name__=='__main__':build()
