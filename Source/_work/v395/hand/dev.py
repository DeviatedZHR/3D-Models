from pathlib import Path
import numpy as np,bpy,sys,json,runpy
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path.parent/'base.blend'),load_ui=False,use_scripts=False)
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
for i,o in enumerate(obs[8:11],8):
 a=o.data.shape_keys
 if not a:continue
 k=o.shape_key_add(name='39.5_test',from_mix=False)
 N=len(k.data);V=np.empty((N,3),'f');a.key_blocks[0].data.foreach_get('co',V.ravel())
 k.data.foreach_set('co',(V+np.array([.01,.01,.01])@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T).astype('f').ravel())
 s.frame_set(844);bpy.context.view_layer.update()
 before=transf(o) if 'transf' in globals() else P(o);k.value=1;bpy.context.view_layer.update()
 U=ini@np.linalg.inv(bone());print('dev',i,np.max(np.abs((P(o)-before)@U[:3,:3].T-10.)))
 k.value=0
for f in [812,844,944,1000,1052,1056,1060,1065,1192,920]:
 s.frame_set(f)
 W=ini@np.linalg.inv(bone())
 X=[P(o)@W[:3,:3].T+1000*W[:3,3]for o in obs]
 T=[tree(x,i) for i,x in enumerate(X)]
 print('F',f,'contacts',[(i,j,len(hit))for i in range(8,11) for j in [0,1,2,4,5,6,7,8,9]if i>j and (hit:=T[i].overlap(T[j]))],flush=True)

 for i,t in enumerate(T[8:11],8):
  H=[ij[0]for a in T[4:8]for ij in t.overlap(a)]
  if len(H):
   v=F[i][H].ravel();Q=X[i][v];print(i,'X',Q.min(0).round().astype(int),Q.max(0).round().astype(int),'dist',len(np.unique(v)))
