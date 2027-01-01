import bpy,math,json,numpy as np,runpy,sys
from mathutils import Vector,Matrix
from pathlib import Path
v=Path(__file__).resolve().parent
p=v.parents[1]/'v36/master.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1)
R=s.objects['RIG_FEMEND'];B=R.pose.bones['DEF-Head'];F=s.objects['S_actor_endminf_face_01_lod0'];L=s.objects['13 · Studio'];sun=s.objects['主光 · 天光']

ctrl=bpy.data.objects.new('Face test',None);s.collection.objects.link(ctrl)
result=runpy.run_path(str(v/'apply.py'))['apply'](s,ctrl);print(result,flush=True)
if 'reopen' in sys.argv:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(v/'tmp.blend'),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(v/'tmp.blend'),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1)
 R=s.objects['RIG_FEMEND'];B=R.pose.bones['DEF-Head'];F=s.objects['S_actor_endminf_face_01_lod0'];L=s.objects['13 · Studio'];sun=s.objects['主光 · 天光'];ctrl=s.objects['Face test']
T=R.matrix_world@B.matrix;Q=bpy.data.node_groups[result['node_group']]
data={}
for f in [1,221,245,273,325,385]:
 for j,d in enumerate([(-.52954727,-.3587255,.76869738),(.788,-.536,.311),(0,-1,.0)]):
  for k,b in zip('XYZ',d):L['Key'+k+'34']=b
  L.update_tag();s.frame_set(f);bpy.context.view_layer.update()
  direction=sun.matrix_world.to_quaternion()@Vector((0,0,1))
  gt=(R.matrix_world@B.matrix@T.inverted()).to_quaternion().inverted()@direction
  obs=Vector([ctrl['HeadLight'+k] for k in 'XYZ'])
  obs2=Vector([a.default_value for a in Q.nodes['Combine XYZ'].inputs])
  data[(f,j)]=[list(gt),list(obs),list(obs2),(obs-gt).length,(obs2-gt).length]
  print(f,j,np.round(gt,4),np.round(obs,4),np.round(obs2,4),(obs2-gt).length,flush=True)
print('VALID',[(f.driver.is_simple_expression,f.driver.is_valid,f.is_valid)for f in list(ctrl.animation_data.drivers)+list(Q.animation_data.drivers)])
(v/'test.json').write_text(json.dumps({str(k):d for k,d in data.items()}),'utf8')
assert max(l[4]for l in data.values())<1e-5

