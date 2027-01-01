from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base539 import *
from master538 import gray,frame
import pose539,knee539,seam539,fit539,tempfile,shutil
def update(sc,oo,src):
 pose539.apply(sc,oo,src)
 knee539.apply(sc,oo,src)
 seam539.apply(sc,oo,src)
 fit539.apply(sc,oo,src)
 import finish539;finish539.apply(sc,oo,src)
 import cloth538 as cl
 # Replay the final clearance masks once, after both layers have been built.
 for n in ('Dress','0940'):
  val=np.load(R9/'Tools'/('reserve'+n+'.npy'))
  o=oo[n]
  for key in (['V539_w'] if n=='Dress' else ['V539_w','V539b_w','V539_d']):
   a=np.empty(len(val) if key[-1]=='w' else (len(val),3),'f')
   o.data.attributes[key].data.foreach_get('value' if a.ndim==1 else 'vector',a.ravel())
   if a.ndim==1:cl.attr(o,key,a*val)
   else:cl.attr(o,key,a*val[:,None],'FLOAT_VECTOR')
  o.update_tag()
 activate(sc,0)
def build():
 base,oo0,src0=get()
 nm=base.name
 for s in list(B.scenes):
  if s!=base:B.scenes.remove(s)
 for tx in list(B.texts):
  if '使用说明'in tx.name:B.texts.remove(tx)
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 base.name='00  W1 · V53.8 对照'
 with tempfile.TemporaryDirectory(dir=U9) as tmp:
  copy=Path(tmp)/"W1.blend";shutil.copyfile(p8,copy)
  with B.libraries.load(str(copy),link=False)as (a,b):b.scenes=[nm]
 s=b.scenes[0];activate(s,0);oo=ids(s);src=srcarm(s)
 assert src!=src0 and not any(o.data==oo0[n].data for n,o in oo.items())
 s.name='01  W2 · 贴合与坐姿';s['trial']='W2'
 update(s,oo,src)
 graymat=mat('539 · 柔灰',(.57,.61,.675));sh=mat('539 · 安全裤',(.262,.32,.405))
 for sc in (base,s):
  gray(sc,graymat,sh);activate(sc,171);frame(sc)
  for obj in sc.objects:
   if obj.get('surface53') or obj==srcarm(sc):obj.hide_set(True)
  print(sc.name,len(sc.objects),flush=True)
 print('images',[(i.name,len(i.packed_files))for i in B.images if i.source=='FILE' and not i.packed_file and i.users][:8])
 tx=B.texts.new('00 · V53.9 使用说明')
 tx.write("""基石少女　/　V53.9 调整试版
00 W1 保留 V53.8；01 W2 为本次调整。11 和 12 为对应的人体灰模。
F000 初始，F013 平举，F037 举臂，F085 挥手，F130 交臂，F140 迈步，F150 屈膝，F160 坐姿，F163 起身，F171 站立。
小刻 PMX 源骨驱动原变形骨。F151–169 按参考坐姿下沉量与原有足踝轨迹重解。项目测试动作，不含游戏原生全身动画。
内搭 Dress 与 0940 在求值后逐层贴合，衣领、前襟及腋下保留结构余量。0940 和 0939 在焊接前保持同位点重合。
膝部替换原 41.5% 膝前限制，接入小刻两腿的原始权重，膝窝及袜筒按压缩空间过渡。动作源与衣物专属控制保留。
""")
 activate(s,171);C.view_layer.objects.active=oo['0940'];bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(p9),compress=True,relative_remap=False)
if __name__=='__main__':build()
