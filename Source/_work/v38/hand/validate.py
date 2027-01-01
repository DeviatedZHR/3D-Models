import bpy,sys,numpy as np,runpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Euler,Vector
from math import radians as d
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else ['master']
tag=args[0]if args else 'master'
bpy.ops.wm.open_mainfile(filepath=str(v.parent/(tag+'.blend')),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones;h=O['手掌与前臂.L']
def pos(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=e.data
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 W=np.array(e.matrix_world)
 return (pp@W[:3,:3].T+W[:3,3])*1000
def faces(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [f.vertices[:]for f in e.data.loop_triangles]
def local(X):
 W=np.array((R.matrix_world@B['DEF-Wrist.L'].matrix).inverted())
 return X@W[:3,:3].T+W[:3,3]*1e3
from mathutils import Matrix
from collections import Counter
S=['L','R'];D=['手掌与前臂','31 · 白色内袖','31 · 阔口袖筒','31 · 连肩长袖','31 · 袖箍与星扣']
parts=[[O[q+'.'+side] for q in D]for side in S]
F={o:faces(o)for line in parts for o in line}
fs={o:[set(f)for f in F[o]]for o in [parts[0][0],parts[1][0]]}
labels={}
for line in parts:
 o=line[0];mesh=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 labels[o]=[o.vertex_groups[max(vert.groups,key=lambda x:x.weight).group].name.split('.')[0].removeprefix('DEF-Finger_')for vert in mesh.vertices]
def evalone(line):
 p=[pos(q)for q in line]
 tree=[BVHTree.FromPolygons(X.tolist(),F[ob],all_triangles=True)for X,ob in zip(p,line)]
 o=line[0]
 pairs=[(a,b)for a,b in tree[0].overlap(tree[0])if a<b and fs[o][a].isdisjoint(fs[o][b])]
 names=Counter('/'.join(sorted([labels[o][F[o][i][0]],labels[o][F[o][j][0]]]))for i,j in pairs)
 return dict(hand_self=len(pairs),white_hand=len(tree[0].overlap(tree[1])),cuff_hand=len(tree[0].overlap(tree[2])),blue_hand=len(tree[0].overlap(tree[3])),metal_hand=len(tree[0].overlap(tree[4])),white_cuff=len(tree[1].overlap(tree[2])),white_blue=len(tree[1].overlap(tree[3])),detail=dict(names))
def snapshot():
 return {o.name:pos(o)for line in parts for o in line}
def compare(base):
 return {n:float(np.max(np.linalg.norm(pos(O[n])-p,axis=1))) for n,p in base.items()}
neutral=snapshot();press={};rot={};results={};maxs={}
for f in [161,169]:
 s.frame_set(f)
 if f==161:X=snapshot()
 else:press['F161-169']=compare(X)
s.frame_set(1)
for side in S:
 b=B['FK-Finger_Thumb1.'+side];M=b.matrix_basis.copy()
 for ax in 'XYZ':
  b.matrix_basis=M@Matrix.Rotation(d(20),4,ax);bpy.context.view_layer.update()
  press['20'+ax+'.'+side]=compare(neutral)
  b.matrix_basis=M;bpy.context.view_layer.update()
allframes=[*range(123,178),*range(701,981)]
if len(args)>1 and args[1]=='quick':allframes=[1,137,149,161,169,757,818,821,825,827,830,833,835,837,840,843,845,849,852,859,860,861,868,869,870,918,924,927,930,933,937,941,950,955,958,961,964,968,980]
last=None
for f in allframes:
 s.frame_set(f);r=[evalone(line)for line in parts];results[f]=r
 now=[B['DEF-Forearm_2.'+side].matrix.to_quaternion().copy()for side in S]
 if last and f-old==1:
  rot[f]=[float(np.degrees(a.rotation_difference(b).angle))for a,b in zip(last,now)]
 last=now;old=f
 if f%20==0 or any(x['hand_self']or x['white_hand']or x['cuff_hand']or x['blue_hand']for x in r):
  print(f,[{k:v for k,v in q.items()if v}for q in r],flush=True)
keys=[k for k in r[0] if k!='detail']
for k in keys:
 t=[(q[i][k],f,'LR'[i])for f,q in results.items()for i in range(2)]
 maxs[k]=dict(max_contact=max(t),frames=len({f for h,f,i in t if h}))
print('max',maxs,flush=True)
s.frame_set(980)
a=dict(name=tag,revision=bpy.app.version_string,frames=len(allframes),objects=[x.name for line in parts for x in line],press=press,reset=compare(neutral),stats=maxs,rot=rot,results=results)
(v/(tag+('_quick'if len(args)>1 else '_hands')+'.json')).write_text(json.dumps(a,ensure_ascii=False,indent=1),'utf8')
print('DONE',max(x[k]for x in press.values()for k in x if '31 ·'in k),max(a['reset'].values()),flush=True)
