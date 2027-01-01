from pathlib import Path
import sys,shutil,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base5311 import *
from master538 import gray,frame
from master535 import annotate
names=['X1 原版对照','髋根与膝窝','分段裙摆','肩口内贴边']
def build():
 s0,o0,a0=y0();name=s0.name
 for s in list(B.scenes):
  if s!=s0:B.scenes.remove(s)
 for tx in list(B.texts):
  if '使用说明'in tx.name or '审阅' in tx.name:B.texts.remove(tx)
 purge=lambda:bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 purge()
 arr=[];rigs=[];keys=[]
 for i in range(4):
  tag=f'Y{i}'
  if not i:s=s0
  else:
   with tempfile.TemporaryDirectory(dir=U11) as tmp:
    copy=Path(tmp)/(tag+'.blend');shutil.copyfile(p10,copy)
    with B.libraries.load(str(copy),link=False) as (a,b):b.scenes=[name]
    s=b.scenes[0]
  s.name=f'0{i}  {tag} · '+names[i];s['trial']=tag
  sc,oo,src=prepare(s,tag)
  assert src not in rigs and oo['0972'].data not in keys
  arr.append(sc);rigs.append(src);keys.append(oo['0972'].data)
  print('READY',s.name,len(s.objects),flush=True)
  if i:purge()
 graymat=mat('5311 · 柔灰',(.57,.61,.675));sh=mat('5311 · 安全裤',(.262,.32,.405))
 for sc in arr:
  gray(sc,graymat,sh);activate(sc,171);frame(sc);annotate(sc)
  for ob in sc.objects:
   if ob.get('surface53') or ob==srcarm(sc):ob.hide_set(True)
 for sc in B.scenes:
  if sc.get('trial','').startswith('GY'):sc.name='1'+sc['trial'][-1]+'  '+sc['trial'][1:]+' · 人体灰模'
  for f,t in [(154,'屈膝接近'),(163,'起身')]:sc.timeline_markers.new(t,frame=f)
  sc.frame_start=0;sc.frame_end=171
 tx=B.texts.new('00 · V53.11 使用说明')
 tx.write("""基石少女    V53.11     /    四组可编辑场景
00–03 穿衣，10–13 为对应人体灰模。切换场景后请跳到相同帧。
Y0 保留 V53.10-X1 作为对照。Y1 加入髋部、安全裤和膝后校正。
Y2 继承 Y1，裙摆增加分段垂坠和坐姿承托。Y3 继承 Y2，增加肩口内贴边。
F000 初始，F013 平举，F037 举臂，F085 挥手，F130 交臂，F140 迈步，F150 半蹲，F154 过渡，F160 坐姿，F163 起身，F171 站姿。
使用既有测试动作，坐姿采用项目约定的座面高度。不同座椅、原生游戏动作仍需独立验证。
如要查看骨架，请开启叠加并在大纲中显示对应骨架。各组使用相同动作，灰模与各自的穿衣版共享骨架。""")
 activate(arr[3],171);C.view_layer.objects.active=ids(arr[3])['0940'];bpy.ops.object.select_all(action='DESELECT')
 purge()
 print('DATA',[(s.name,s.get('trial'))for s in B.scenes],[(x.name,x.users) for x in B.libraries],[(i.name,i.filepath)for i in B.images if i.source=='FILE' and not i.packed_file and i.users][:5],flush=True)
 for lib in list(B.libraries):
  assert not list(lib.users_id),list(lib.users_id)[:3]
  B.libraries.remove(lib)
 assert len(B.scenes)==8 and not B.libraries[:] and not any(i.source=='FILE' and not i.packed_file and i.users for i in B.images)
 bpy.ops.wm.save_as_mainfile(filepath=str(p11),compress=True,relative_remap=False)
if __name__=='__main__':build()
