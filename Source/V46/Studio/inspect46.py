import bpy,sys,numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parents[1]
sup=np.load(p/'Body/support.npz')
rig=json.loads((p/'Motion/rig156.json').read_bytes())
for game in [True,False]:
 f=next((p.parent/'V45').glob('*'+('游戏运行版'if game else '制作母版')+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(t for t in bpy.data.scenes if t.name.startswith(('01','40')))
 arm=s.objects['Keystone'if game else 'RIG_FEMEND']
 print('RIG',arm.name,arm.matrix_world,[(x,rig[int(x)]['name'])for x in np.unique(sup['ids'])if not arm.data.bones.get(rig[int(x)]['name'])])
 print('BIND',[(x,round(np.linalg.norm(np.array(arm.data.bones[rig[int(x)]['name']].head_local)-np.array(rig[int(x)]['pivot'])),6))for x in np.unique(sup['ids'])if arm.data.bones.get(rig[int(x)]['name'])])
 print('SCENE',s.name,s.render.engine,s.camera,[(o.name,o.type,o.hide_render)for o in s.objects if o.type in ('CAMERA','LIGHT')][:14],s.view_settings.view_transform,s.render.use_compositing)
 print('MAT',[(o.name,[x.name for x in o.data.materials if x][:4])for o in s.objects if o.type=='MESH' and ('内裙' in o.name or '0946' in o.name or '蓝开襟' in o.name or '0940' in o.name)])
 print('SHAPE',len(s.objects))

