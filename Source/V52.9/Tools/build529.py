from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assembly import *
stamp=args[0];base=original()
assert sha(dst)=='c0b13ee23daabe2c8ddb3419c2395238e9a2ef1ca7c9aca524247cb15c22929c'
srcs={s['trial']:s for s in B.scenes}
out={};data={}
for j,k in enumerate(['C3+D3','E1','E2','E3']):
 if 'mini'in args and j not in (0,2):continue
 sc=out[k]=clone(base,k);data[k]=create(sc,srcs,j)
 assert abs(data[k]['base']['max_shift_mm']-23.4467)<.001
 sc.name=['00 · C3 + D3 对照','01 · E1 自然过渡','02 · E2 均衡填充','03 · E3 红线轮廓'][j];sc.frame_set(1)
 camera(sc,'0');sc.render.resolution_x=968;sc.render.resolution_y=1320
 for f in [0,1,5,13,25,37,85]:
  sc.frame_set(f);C.view_layer.update()
  mm={n:(p*.001,i)for n,(p,i)in read_meshes(sc).items()};cc=v8.contacts(mm,{'Metal','Seat','Pin'})['hits'];pp=v8.panels(mm)
  print('CHECK',k,f,cc,{i:len(v)for i,v in pp.items()},flush=True)
  if j==0 and f in [0,1,37]:
   orig=srcs[{0:'A',1:'R',37:'U'}[f]+'R2'];o=piece(orig,'Metal');backup=o.data;o.data=backup.copy();forge.dress(o,3,3)
   b=v8.meshdata(orig);o.data=backup
   worst={i:round(float(abs(m-b[i][0]).max()*1000),4)for i,(m,t)in mm.items()if abs(m-b[i][0]).max()>.000002}
   data[k]['source'+str(f)]=worst
   print('BASIS',f,worst,flush=True);C.window.scene=sc
 sc.frame_set(1)
C.window.scene=out['E2']
for sc in list(B.scenes):
 if sc not in out.values():B.scenes.remove(sc)
for t in list(B.texts):
 if t.name.startswith('00 · V52.8'):B.texts.remove(t)
t=B.texts.new('00 · V52.9 比较指南')
t.write('V52.9  |  基石少女 · 穿衣与举臂研究\n00 是 C3 主弧与 D3 浮雕组合，01–03 分别为 E1、E2、E3。默认 E2 预览，等待选型。\n时间线 1–109 帧，24 fps。第 0 帧为 A 字，1 垂臂，13 平举，25 斜上，37 过顶，73 回落，85–99 右手招呼。\n独立网格与骨架，保留 156 骨静置矩阵和命名。修改材质前请按需要创建单用户副本。\n通过 529 几何节点实时定位袖章与肩扣，形态键调整发梢。运行版导出前需要转换几何节点并重做碰撞标定。\n原型 · 宁嗲我叫那路多。')
if hasattr(C.preferences.filepaths,"file_preview_type"):C.preferences.filepaths.file_preview_type="NONE"
path=ROOT/('Blender/V52.9-基石少女.blend' if stamp=='final'else 'Temp/'+stamp+'.blend')
assert not path.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
dump(ROOT/('Audit/build.json'if stamp=='final'else 'Temp/'+stamp+'.json'),data)
print('saved',path,path.stat().st_size,flush=True)
