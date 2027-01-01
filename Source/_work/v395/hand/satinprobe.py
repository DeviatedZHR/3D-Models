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
runpy.run_path(str(path/'adapt.py'))['apply'](s)


s.frame_set(1)
for o in [sel('31 · '+n)for n in ['右叶','左叶','蓝缎','银星胸']]:
 X=P(o);print(o.name,'verts',len(X),'bounds',np.round(X.min(0)),np.round(X.max(0)))
 print('groups',[(g.name,sum(1 for v in o.data.vertices if any(t.group==g.index and t.weight>.001 for t in v.groups)))for g in o.vertex_groups if any(t.group==g.index and t.weight>.001 for v in o.data.vertices for t in v.groups)][:16])
 print('mods',[(m.name,m.type) for m in o.modifiers])
 if '蓝缎' in o.name:print('samples',[(i,np.round(q).astype(int).tolist())for i,q in enumerate(X)if i%12==0])
print('C',B['V36-Rigid-Chest'].matrix)
def bone(n):return np.array(r.matrix_world@B[n].matrix)
ini=bone('V36-Rigid-Chest')
for f in [740,813,844,915,920,944,1000,1050,1065,1192]:
 s.frame_set(f);W=ini@np.linalg.inv(bone('V36-Rigid-Chest'))
 def transf(o):return P(o)@W[:3,:3].T+1000*W[:3,3]
 X=transf(extra[1]);print(f,np.round(X.min(0)),np.round(X.max(0)))
 for o in hands+sleeves:
  pts=transf(o);pts=pts[(abs(pts[:,0])<118)&(pts[:,2]<1220)&(pts[:,2]>912)]
  if len(pts):print(o.name,np.round(pts.min(0)),np.round(pts.max(0)))
