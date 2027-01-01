"""Builds both V44 editions from the preserved V43 assets. No original file writes."""
import json,sys,bpy,numpy as np,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
import split,collar,pack,independent
trial='--trial' in sys.argv
out=p/'Frames' if trial else p.parent
mapping=json.loads((p/'names.json').read_text('utf8'))
frames,cor=split.collect(trial=trial)
def run(role):
 game='游戏' in role
 src=next((p.parents[1]/'V43').glob('*'+role+'.blend'))
 dest=out/src.name.replace('V43','V44')
 assert not dest.exists() or trial or '--update' in sys.argv
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(o for o in bpy.data.scenes if o.name.startswith(('01','40')))
 s.frame_set(1)
 if not game:independent.extend(s)
 c=pack.control(s)
 desc=None
 key=collar.add(s,game)
 pack.bind(key,'value',c,pack.GC)
 report={'source':src.name,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scene':s.name,'maps':{}}
 for n,d in cor.items():
  if n=='Game_0947':continue
  o=s.objects[n if game else mapping[n]]
  report['maps'][n]=pack.apply(o,c,desc,n,frames,d)
  print('BOUND',n,report['maps'][n],flush=True)
 s.frame_set(1);bpy.context.view_layer.update()
 txt=bpy.data.texts.new('00 · V44 接触开关和回放')
 txt.write('基石少女 V44 · '+role+'\n来自 '+src.name+'\nV34 眼型、V43 锁骨、表情与动捕保留。\n对象 V44 · 接触修正 > 自定义属性可分别调节立领回折、内裙与侧裙、开襟与腰饰、长袖与袖口。0 关闭，1 开启，也可设置中间值。\n立领使用蒙皮前局部形态键，其余各组使用蒙皮后几何节点对两帧间的局部变形进行插值。位移表内嵌，无需运行 Python。\nF701–1276 主片、F1301–1397 独立转身。接触数据仅适用于对应原始动画及帧率。改动动作时应先关闭这些修正并重算，不要沿用旧表。\n原始模型与资料限个人学习研究。保留各素材原署名和全部使用限制。')
 s['KeystoneVersion']='44'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 print('SAVED',dest,flush=True)
 if game and trial:
  bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
  s=bpy.context.scene;c=s.objects[pack.CONTROL]
 for f in [719,893,1065,1192,1344]:
  s.frame_set(f)
  def pts():return {n:collar.world(s.objects[n if game else mapping[n]]) for n in cor}
  yes=pts()
  for k in (pack.GT,pack.GS,pack.GW,pack.GC):c[k]=0.
  c.update_tag();bpy.context.view_layer.update()
  no=pts()
  for k in (pack.GT,pack.GS,pack.GW,pack.GC):c[k]=1.
  c.update_tag();bpy.context.view_layer.update()
  err={n:np.max(abs(yes[n]-no[n]-cor[n][frames==f]))*1000 for n in cor}
  print('CHECK',role,f,'mm',[(n,round(float(v),5))for n,v in err.items()],flush=True)
  if game:assert max(err.values())<.002
 return report
both={k:run(k)for k in ['游戏运行版','制作母版']}
(p/('trial.json' if trial else 'build.json')).write_text(json.dumps(both,ensure_ascii=False,indent=2),'utf8')
