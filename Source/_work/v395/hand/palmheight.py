from pathlib import Path
import numpy as np,bpy,sys,json,runpy
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path/'testflat.blend'),load_ui=False,use_scripts=False)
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


C=[sel(n)for n in ['31 · 右叶','31 · 左叶','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 白色内袖.L','31 · 白色内袖.R']]
O+=C;dg=bpy.context.evaluated_depsgraph_get()
F=[np.array([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O]

out={}
for f in [1000,960,980,1018,1030]:
 s.frame_set(f)
 X=[P(o)for o in O]
 trees=[BVHTree.FromPolygons(x.tolist(),F[i].tolist(),all_triangles=True)for i,x in enumerate(X[:3])]
 stats=[]
 for j,h in enumerate('LR'):
  M=np.array(B['IK-Wrist.'+h].matrix);W=M[:3,3]*1000;R=M[:3,:3];Q=X[6+j];q=(Q-W)@R
  # Inner surface of palm, heel to distal palm, excluding digit ends.
  samples=Q[(q[:,1]>24)&(q[:,1]<70)&((1-2*j)*q[:,0]<-4)]
  z=np.array([min(t.find_nearest(v)[3]for t in trees)for v in samples])
  stats.append(dict(n=len(z),min_mm=float(z.min()),p10_mm=float(np.percentile(z,10)),mid_mm=float(np.median(z)),down=float((-1+2*j)*R[2,0])))
 out[f]=stats;print(f,stats,flush=True)
(path/'palmheight.json').write_text(json.dumps(out,indent=1))
