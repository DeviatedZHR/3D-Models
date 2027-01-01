from pathlib import Path
import sys,shutil,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b14 import *
from master538 import gray,frame
from master535 import annotate
names=['V53.13 对照','V53.14 贴身内搭与裁片']
def build():
 s0,o0,a0=initial();name=s0.name;C.preferences.filepaths.save_version=0
 for s in list(B.scenes):
  if s!=s0:B.scenes.remove(s)
 for tx in list(B.texts):
  if '使用说明'in tx.name or '审阅' in tx.name:B.texts.remove(tx)
 purge=lambda:bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 purge()
 arr=[];rigs=[];keys=[]
 for i in range(2):
  tag=['A1','B1'][i]
  if not i:s=s0
  else:
   with tempfile.TemporaryDirectory(dir=temp) as tmp:
    copy=Path(tmp)/(tag+'.blend');shutil.copyfile(p13,copy)
    with B.libraries.load(str(copy),link=False) as (a,b):b.scenes=[name]
    s=b.scenes[0]
  s.name=f'0{i}  {tag} · '+names[i];s['trial']=tag
  activate(s,0);sc,oo,src=s,ids(s),srcarm(s)
  if i:revise(sc,oo,src)
  assert src not in rigs and oo['0972'].data not in keys
  arr.append(sc);rigs.append(src);keys.append(oo['0972'].data)
  print('READY',s.name,len(s.objects),flush=True)
  if i:purge()
 graymat=mat('5314 · 柔灰',(.57,.61,.675));sh=mat('5314 · 安全裤',(.262,.32,.405))
 for sc in arr:
  gray(sc,graymat,sh);activate(sc,160);frame(sc)
  for ob in sc.objects:
   if ob.get('surface53') or ob==srcarm(sc):ob.hide_set(True)
 for sc in B.scenes:
  if sc.get('trial','').startswith('G'):sc.name='1'+str(int(sc['trial']=='GB1'))+'  '+sc['trial'][1:]+' · 人体灰模'
  sc.frame_start=0;sc.frame_end=171;activate(sc,160)
 tx=B.texts.new('00 · V53.14 使用说明')
 tx.write("""基石少女    V53.14   /   A1 与 B1 对照
00、01 为穿衣场景，10、11 为对应灰模。A1 保留原版。B1 白色内搭直接从变形后的身体曲面裁取，沿法线外扩，袖窿、领缘渐薄，腹部过渡到原裙摆。白裙下摆和蓝外衣保留隐藏驱动，请勿删除。UV 仅作裁片预览，尚未进行 V54 贴图制作。动作帧与座椅高度沿用 A1，请对照同一帧。F144 查看蹲下前的侧幅，F160 查看坐姿，F165 查看起身。
F000 初始，F013 平举，F037 举臂，F085 挥手，F130 交臂，F140 迈步，F150 半蹲，F154 过渡，F160 坐姿，F163 起身，F171 站姿。
使用既有测试动作，坐姿采用项目约定的座面高度。不同座椅、原生游戏动作仍需独立验证。
如要查看骨架，请开启叠加并在大纲中显示对应骨架。各组使用相同动作，灰模与各自的穿衣版共享骨架。""")
 activate(arr[1],171);C.view_layer.objects.active=ids(arr[1])['0940'];bpy.ops.object.select_all(action='DESELECT')
 purge()
 print('DATA',[(s.name,s.get('trial'))for s in B.scenes],[(x.name,x.users) for x in B.libraries],[(i.name,i.filepath)for i in B.images if i.source=='FILE' and not i.packed_file and i.users][:5],flush=True)
 for lib in list(B.libraries):
  assert not list(lib.users_id),list(lib.users_id)[:3]
  B.libraries.remove(lib)
 assert len(B.scenes)==4 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
 bpy.ops.wm.save_as_mainfile(filepath=str(p14),compress=True,relative_remap=False)
if __name__=='__main__':build()
