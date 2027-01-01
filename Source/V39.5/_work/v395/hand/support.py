from pathlib import Path
import numpy as np,bpy,sys,json,runpy
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path.parent/'satin.blend'),load_ui=False,use_scripts=False)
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

ms=[sel("31 · "+x)for x in ('右叶','左叶','蓝缎','银星胸')]
obs=g+hands+sleeves+ms
dg=bpy.context.evaluated_depsgraph_get();F=[np.array([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in obs];fl=[f.tolist()for f in F]
s.frame_set(1)
bone=lambda:np.array(r.matrix_world@B['V36-Rigid-Chest'].matrix);ini=bone()
def tree(A,index):return BVHTree.FromPolygons(A.tolist(),fl[index],all_triangles=True)

np.savez(path/'support.npz',**{str(i):f for i,f in enumerate(F)})
for f in [1056,1060,1058,1055,1061]+[t for t in range(1040,1076)if t not in[1056,1060,1058,1055,1061]]:
 s.frame_set(f)
 W=ini@np.linalg.inv(bone())
 X=[P(o)@W[:3,:3].T+1000*W[:3,3]for o in obs]
 np.savez(path/f'sup{f}.npz',**{str(i):f for i,f in enumerate(X)})
 T=[tree(x,i) for i,x in enumerate(X)]
 k=[(i,j,len(hit))for i in range(8,11) for j in [0,1,2,4,5,6,7,8,9,11]if (i!=j and (i>j or j==11)) and (hit:=T[i].overlap(T[j]))]
 print('F',f,k,flush=True)
 if f not in [1056,1060]:continue
 for i,t in enumerate(T[8:11],8):
  print(' ',i,end=' ')
  for j,v in enumerate(X[i][::20]):
   outer=max((pt[0][1]for q in T[4:8] if(pt:=q.ray_cast((v[0],100,v[2]),(0,-1,0),600))[0]!=None),default=-500)
   inner=min((pt[0][1]for q in T[:3] if(pt:=q.ray_cast((v[0],-500,v[2]),(0,1,0),600))[0]!=None),default=0)
   if outer>-160:print(v.round().astype(int).tolist(),':',round(outer-v[1]),round(inner-v[1]),end='; ')
  print(flush=True)
