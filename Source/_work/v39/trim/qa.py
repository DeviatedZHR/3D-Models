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

def tree0(P,F):return BVHTree.FromPolygons(P.tolist(),F,all_triangles=True)
path=Path(sys.argv[-1]).resolve() if len(sys.argv)>1 and sys.argv[-1].endswith('.blend') else v/'test.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
A=names[:11]+[n[:-1]+'R' for n in names[7:11]]+['手掌与前臂.L','手掌与前臂.R']
O=[s.objects[q] for q in A];F=[faces(o) for o in O]
edges=[(i,j)for i in (3,4,5)for j in (0,1,2,3,4,5,6) if j<i or j==6]+[(i+l,j+l) for l in (0,4) for i,j in ((7,8),(7,9),(8,9),(8,10))]+[(i,j)for i in (8,12) for j in range(6)]
edges+=[(8,15),(12,16),(7,15),(11,16)]
out={};clear={};st=time.time();thumb={};hem={};seam={};Neck=O[5];orig=pos(Neck)
R=s.objects['RIG_FEMEND'];S=next(o for o in s.objects if o.name.startswith('35 · 肩缝'))
neutral=[pos(o) for o in O[7:15]]
for side in 'LR':
 thumbBone=R.pose.bones['FK-Finger_Thumb1.'+side];base=thumbBone.matrix_basis.copy()
 for axis in 'XYZ':
  thumbBone.matrix_basis=base@Matrix.Rotation(d(20),4,axis);bpy.context.view_layer.update()
  thumb[side+axis]=max(float(np.max(np.linalg.norm(x-pos(o),axis=1)))for o,x in zip(O[7:15],neutral))
  thumbBone.matrix_basis=base;bpy.context.view_layer.update()
for f in [1,161,169]+list(range(701,1161)):
 s.frame_set(f);P=[pos(o)for o in O]
 if f in [1,161,701,980,1160]:clear[f]=P
 def gap(A,B):return [round(float(np.max(np.linalg.norm(a-b,axis=1))),7)for a,b in zip(A,B)]
 if f==169:print('thumb',gap(P,clear[161]),flush=True)
 C=[tree0(a,y)for a,y in zip(P,F)]
 report={f'{i}-{j}':len(C[i].overlap(C[j]))for i,j in edges}
 out[f]=report;X=pos(S);seam[f]=float(np.linalg.norm(X[148]-X[153]))
 if report['5-1']:
  idx=np.unique(np.asarray(F[5])[[i for i,j in C[5].overlap(C[1])]])
  hem[f]=[float(np.min(orig[idx,2])),float(np.max(orig[idx,2]))]
 if f%50==0:print('QA progress',f,round(time.time()-st,1),dict((key,val) for key,val in report.items() if val),flush=True)
print('neutral',gap(clear[701],clear[1]),gap(clear[701],clear[1160]))
stats={}
for key in out[1]:
 x=[(d[key],f)for f,d in out.items()if d[key] and f>=701]
 if x:stats[key]=[max(x),len(x)]
print('summary',stats,flush=True)
(v/(path.stem+'_contact.json')).write_text(json.dumps(dict(parts=A,samples=out,summary=stats,thumb20mm=thumb,edge289mm=seam,ribbonContactRestZmm=hem,final_vs_701_mm=gap(clear[701],clear[1160])),ensure_ascii=False,indent=1),'utf8')

