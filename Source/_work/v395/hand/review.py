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
print([(o.name,len(o.data.vertices),len(P(o))) for o in O],flush=True)

dg=bpy.context.evaluated_depsgraph_get()
F=[np.asarray([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O];F0=[f.tolist()for f in F];dg=None
P0=[P(o)for o in O]
for t in [1000,920,844,1192,915,945,941,935,931,940,1065,701,719,740,775,798,813,825,844,874,893,902,914,920,944,970,1000,1038,1065,1115,1146,1192,1238]:
 s.frame_set(t);X=[P(o)for o in O]
 trees=[BVHTree.FromPolygons(x.tolist(),F0[i],all_triangles=True) for i,x in enumerate(X)]
 hits={f'{i}-{j}':len(y) for i in range(6,10)for j in list(range(6))+([7,9]if i in [6,8]else[])if (y:=trees[i].overlap(trees[j]))}
 palm=[]
 for ix in (6,7):
  h=X[ix][np.where(np.abs(P0[ix][:,0])>416)[0][::24]]
  best=min((ar[3],k)for k in [0,1,2,4]for q in h if (ar:=trees[k].find_nearest(q)))
  palm.append((round(best[0],1),best[1]))
 print(t,palm,'h:',hits,'w:',[np.round(np.asarray(B['IK-Wrist.'+h].head)*1000).astype(int).tolist()for h in 'LR'],'tips:',[np.round(x[x[:,2].argmin()]).astype(int).tolist()for x in X[6:8]],'hips:',np.round(np.array(B['TORSO-Spine'].head)*1000).astype(int).tolist(),flush=True)
