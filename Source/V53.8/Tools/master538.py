import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx538 import *
import knee538,cloth538,front538,aux538
from master535 import frame,annotate
def update(s,oo,src):
 activate(s,0)
 front538.apply(s,oo,src)
 knee538.apply(s,oo,src)
 cloth538.apply(s,oo,src)
 aux538.apply(s,oo,src)
 front538.relax(s,oo,src)
 activate(s,0)
def gray(s,mat0,shortmat):
 n=s['trial'];gs=B.scenes.new('1'+n[-1]+'  '+n+' · 灰模')
 gs['trial']='G'+n;gs.world=s.world
 oo=ids(s)
 for o in s.objects:
  if o.type in ['LIGHT','CAMERA','ARMATURE']:gs.collection.objects.link(o)
 gs.camera=s.camera
 for lab in (k.head+' 0972 0973').split():
  if lab not in oo:continue
  o=oo[lab].copy();o.name='灰模 '+n+' / '+lab;gs.collection.objects.link(o)
  for m in list(o.modifiers):
   if m.type=='MASK':o.modifiers.remove(m)
  for sl in o.material_slots:
   sl.link='OBJECT';sl.material=shortmat if lab=='0973' else mat0
 annotate(gs);activate(gs,0)
def build():
 base,oo0,src0=begin();nm=base.name
 assert hashlib.sha256(p7.read_bytes()).hexdigest()==json.loads((A7/'structure537.json').read_text())['hash']
 for s in list(B.scenes):
  if s!=base:B.scenes.remove(s)
 for tx in list(B.texts):
  if '使用说明' in tx.name or '审阅' in tx.name:B.texts.remove(tx)

 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 base.name='00  W0 · V53.7-V2＋K2';base['trial']='W0'
 import tempfile,shutil
 with tempfile.TemporaryDirectory(dir=U8) as tmp:
  copy=Path(tmp)/"K2.blend";shutil.copyfile(p7,copy)
  with B.libraries.load(str(copy),link=False)as (a,b):b.scenes=[nm]
 s=b.scenes[0];activate(s,0);oo=ids(s);src=srcarm(s)
 assert src!=src0 and not any(o.data==oo0[n].data for n,o in oo.items())
 s.name='01  W1 · 贴合与屈膝';s['trial']='W1'
 update(s,oo,src)
 graymat=mat('538 · 柔灰',(.57,.61,.675));sh=mat('538 · 安全裤',(.262,.32,.405))
 for sc in (base,s):
  gray(sc,graymat,sh);activate(sc,171);frame(sc)
  for obj in sc.objects:
   if obj.get('surface53') or obj==srcarm(sc):obj.hide_set(True)
  print(sc.name,len(sc.objects),flush=True)
 tx=B.texts.new('00 · V53.8 使用说明')
 tx.write("""基石少女　/　V53.8　　待确认
00 W0 保留 V53.7-V2＋K2，01 W1 为新版。10 和 11 为对应灰模。衣层几何在 01 中可直接比较。
F000 初始，F013 平举，F037 举臂，F085 挥手，F130 交臂，F140 迈步，F150 屈膝，F160 坐姿，F163 起身，F171 站立。
沿用小刻 PMX 动作源与基石少女变形骨。显示骨架请在大纲中打开动作源眼睛及视口叠加。
W1 将小刻的腿部 D 骨和对应权重局部直接引入膝部，屈膝时逐渐接入。检查 0972 的第二个骨架修改器及权重混合。
白色与蓝色前片见各自 V53.8 形态键。双臂分别驱动蓝色前片余量。袖片与下摆修改见几何节点。
当前为项目动作重定向与独立驱动测试，非终末地原生全身动画。保留专属控制，动态适配还需用新增动作再测。
""")
 activate(s,171);C.view_layer.objects.active=oo['0940'];bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 print('images',[(i.name,len(i.packed_files))for i in B.images if i.source=='FILE' and not i.packed_file and i.users][:8])
 bpy.ops.wm.save_as_mainfile(filepath=str(p8),compress=True,relative_remap=False)
if __name__=='__main__':build()
