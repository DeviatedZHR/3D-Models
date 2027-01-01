from pathlib import Path
import sys,shutil,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foldbase import *
from master538 import gray,frame
from master535 import annotate
names=['Y3 原始对照','髋前折叠','髋前与后幅']
def build():
 s0,o0,a0=sourceF();name=s0.name;C.preferences.filepaths.save_version=0
 for s in list(B.scenes):
  if s!=s0:B.scenes.remove(s)
 for tx in list(B.texts):
  if '使用说明'in tx.name or '审阅' in tx.name:B.texts.remove(tx)
 purge=lambda:bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 purge()
 arr=[];rigs=[];keys=[]
 for i in range(3):
  tag=f'Y{i+3}'
  if not i:s=s0
  else:
   with tempfile.TemporaryDirectory(dir=cacheF) as tmp:
    copy=Path(tmp)/(tag+'.blend');shutil.copyfile(p11,copy)
    with B.libraries.load(str(copy),link=False) as (a,b):b.scenes=[name]
    s=b.scenes[0]
  s.name=f'0{i}  {tag} · '+names[i];s['trial']=tag
  sc,oo,src=prepareF(s,tag)
  assert src not in rigs and oo['0972'].data not in keys
  arr.append(sc);rigs.append(src);keys.append(oo['0972'].data)
  print('READY',s.name,len(s.objects),flush=True)
  if i:purge()
 graymat=mat('5311 · 柔灰',(.57,.61,.675));sh=mat('5311 · 安全裤',(.262,.32,.405))
 for sc in arr:
  gray(sc,graymat,sh);activate(sc,160);frame(sc)
  for ob in sc.objects:
   if ob.get('surface53') or ob==srcarm(sc):ob.hide_set(True)
 for sc in B.scenes:
  if sc.get('trial','').startswith('GY'):sc.name='1'+str(int(sc['trial'][-1])-3)+'  '+sc['trial'][1:]+' · 人体灰模'
  sc.frame_start=0;sc.frame_end=171;activate(sc,160)
 tx=B.texts.new('00 · V53.11 使用说明')
 tx.write("""基石少女    V53.11     /    三组可编辑场景
00–02 穿衣，10–12 为对应灰模。各场景切到同一帧查看。\nY3 保留原始 V53.11。Y4 单独调整髋前和安全裤。Y5 在 Y4 上收拢白裙与蓝外衣后幅。站立、屈髋过渡与深屈三组修正随双髋角度混合，纵横裁线使用网格求解拟合。\nF171 查看站姿后幅，F150 对照过渡长度，F160 复核髋前和座面。\nF000 初始，F013 平举，F037 举臂，F085 挥手，F130 交臂，F140 迈步，F150 半蹲，F154 过渡，F160 坐姿，F163 起身，F171 站姿。
使用既有测试动作，坐姿采用项目约定的座面高度。不同座椅、原生游戏动作仍需独立验证。
如要查看骨架，请开启叠加并在大纲中显示对应骨架。各组使用相同动作，灰模与各自的穿衣版共享骨架。""")
 activate(arr[2],160);C.view_layer.objects.active=ids(arr[2])['0940'];bpy.ops.object.select_all(action='DESELECT')
 purge()
 print('DATA',[(s.name,s.get('trial'))for s in B.scenes],[(x.name,x.users) for x in B.libraries],[(i.name,i.filepath)for i in B.images if i.source=='FILE' and not i.packed_file and i.users][:5],flush=True)
 for lib in list(B.libraries):
  assert not list(lib.users_id),list(lib.users_id)[:3]
  B.libraries.remove(lib)
 assert len(B.scenes)==6 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
 bpy.ops.wm.save_as_mainfile(filepath=str(masterF),compress=True,relative_remap=False)
if __name__=='__main__':build()
