import bpy,sys,numpy as np,runpy,json,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Vector
from math import sin,cos,radians as d
v=Path(__file__).resolve().parent
def load():
 bpy.ops.wm.open_mainfile(filepath=str(v.parents[1]/'v38/master.blend'),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1);return s
def pos(o,ev=True):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if ev else o;mesh=e.data
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 W=np.array(e.matrix_world)
 return (pp@W[:3,:3].T+W[:3,3])*1000
def faces(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [f.vertices[:]for f in e.data.loop_triangles]
names=['31 · 肩部翻领与兜帽','31 · 钴蓝开襟与后腰','31 · 挂颈内裙与裙摆','31 · 右叶 · 双折领巾','31 · 左叶 · 双折领巾','31 · 蓝缎飘带','31 · 银星胸针与穿环','31 · 白色内袖.L','31 · 阔口袖筒.L','31 · 连肩长袖.L','31 · 袖箍与星扣.L','手掌与前臂.L']
def tree(o):return BVHTree.FromPolygons(pos(o).tolist(),faces(o),all_triangles=True)
def normal(a):return a/max(np.linalg.norm(a),1.e-9)

s=load();B=s.objects['RIG_FEMEND'];R=B.pose.bones;np.set_printoptions(precision=1,suppress=True)
o,u,a,h,c=[s.objects[n]for n in names[7:]]
H=np.array(B.matrix_world@R['DEF-Wrist.L'].head)*1e3;axis=normal(H-np.array(B.matrix_world@R['DEF-Forearm_2.L'].head)*1e3)
def decomp(X): 
 r=X-H;t=r@axis;x=r-t[:,None]*axis
 return t,x,np.linalg.norm(x,axis=1)
for k in [o,u,a,c]:
 x=pos(k);t,r,dst=decomp(x);print(k.name,t.min(),t.max(),dst.min(),dst.max()); 
 if False:
  for j in range(22):print(j,x[j],r[j],t[j],dst[j])

o,a=a,o
s.frame_set(1);t,r,dst=decomp(pos(o))
u0=tree(u);dist=np.array([u0.find_nearest(x)[3]for x in pos(o)])
mask=np.clip((t+129)/49,0,1);mask=mask**2*(3-2*mask)
print('visible',sum(mask>0),dist[mask>.5].min(), np.percentile(dist[mask>.5],[5,50,90]))

P=pos(o);tr=tree(a);W=np.array([tr.find_nearest(x)[3] for x in P])
for f in [1,732,888]:
 s.frame_set(f)
 idx=np.unique(np.array(faces(o))[[i for i,j in tree(o).overlap(tree(a))]])
 for k in idx:print(f,k,P[k],round(t[k],2),round(dst[k],1),round(W[k],2),round(dist[k],2))
print('closest cuff')
for k in np.where((dist<5)&(mask>0))[0]:print(k,P[k],round(t[k],2),round(dst[k],1),round(W[k],2),round(dist[k],2))
