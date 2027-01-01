"""Inspect the exact V45 mother and game meshes in bind pose. Does not save any blend."""
import bpy,json,sys,hashlib
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
names={559:'肩颈 · 挂领内侧',844:'手掌与前臂.R',848:'手掌与前臂.L',849:'双腿 · 原始轮廓',850:'35 · 安全裤 · 靛蓝贴身内层',938:'31 · 连肩长袖.L',939:'31 · 连肩长袖.R',940:'31 · 钴蓝开襟与后腰',946:'31 · 挂颈内裙与裙摆'}
for game in [False,True]:
 file=next((P.parents[1]/'V45').glob('*'+('游戏运行版' if game else '制作母版')+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
 typ='game'if game else'master'
 out=dict(sha256=hashlib.sha256(file.read_bytes()).hexdigest(),objects={})
 store={}
 for k,label in names.items():
  k=str(k);o=s.objects['Game_'+k.zfill(4)if game else label];e=o.evaluated_get(dg)
  m=e.data;m.calc_loop_triangles()
  x=np.array([e.matrix_world@a.co for a in m.vertices]);f=np.array([a.vertices[:] for a in m.loop_triangles],int)
  n=np.array([(e.matrix_world.to_3x3().inverted().transposed()@a.normal).normalized() for a in m.vertices])
  store['v'+k]=x;store['f'+k]=f;store['n'+k]=n
  out['objects'][k]=dict(name=o.name,base_vertices=len(o.data.vertices),evaluated_vertices=len(x),evaluated_faces=len(f),
      modifiers=[m.name for m in o.modifiers if m.show_viewport],base_weights=len(o.vertex_groups),bounds_mm=(1000*np.array([x.min(0),x.max(0)])).round(4).tolist())
 (P/(typ+'_bind.json')).write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
 np.savez_compressed(P/(typ+'_bind.npz'),**store)
 print(typ,flush=True)
