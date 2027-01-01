from pathlib import Path
import numpy as np,bpy,sys,json,runpy
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path.parents[1]/'v385/B.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]
hands=[sel('手掌与前臂.'+ss)for ss in 'LR']
sleeves=[sel('31 · 阔口袖筒.'+ss)for ss in 'LR']
extra=[sel(n)for n in ['双腿','31 · 蓝缎飘带']]
O=g+extra+hands+sleeves
with bpy.data.libraries.load(str(path.parents[1]/'v385/studio2.blend'),link=False)as (fr,to):to.actions=[a for a in fr.actions if a.startswith('38.5 C')and '连续体态' in a]
r.animation_data.action_slot=r.animation_data.action.slots[0]
runpy.run_path(str(path.parent/'lap/adapt.py'))['apply'](s)
s.frame_set(1)
ms=[sel("31 · "+x)for x in ('右叶','左叶','银星胸','斜襟链')]
O=O+ms;dg=bpy.context.evaluated_depsgraph_get()
F=[np.asarray([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O];dg=None
indices=[np.where(abs(P(o)[:,0])>366)[0][::11] for o in hands]
np.savez(path/'F.npz',**{str(i):a for i,a in enumerate(F)})
for t in list(range(882,1094))+list(range(776,882))+list(range(1094,1277))+list(range(701,776)):
 s.frame_set(t)
 X={str(i):(P(o)[indices[i-6]]if i in (6,7)else P(o)).astype('f')for i,o in enumerate(O)}
 for h in 'LR':
  wr=B['IK-Wrist.'+h];X['w'+h]=np.array(wr.head)*1000;X['n'+h]=np.array(wr.matrix)[:3,:3]
 X['T']=np.array([B[k].head for k in ['TORSO-Spine','Thigh.L','Thigh.R','UpperArm.L','UpperArm.R']])*1000
 np.savez(path/('f%d.npz'%t),**X)
 if t%15==11:print('probe',t,flush=True)



