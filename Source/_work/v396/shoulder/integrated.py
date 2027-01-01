import time
import sys,bpy,json,math,numpy as np,runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
v=p.parents[1]/'v395'
args=sys.argv[sys.argv.index('--')+1:]
import hashlib
source=Path(args[0]).resolve() if args else p.parent/'candidate.blend'
tag=args[1] if len(args)>1 else 'integrated'
sha=hashlib.sha256(source.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
s.frame_set(740)
b=B['Properties_Character_Human']
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def xyz(z):return [round(float(x),1)for x in np.array(z)*1000]
ac=r.animation_data.action;bag=next(g for l in ac.layers for st in l.strips for g in st.channelbags)
names=['银发 · 11 主体','S_actor_endminf_face','31 · 连肩长袖.L','31 · 阔口袖筒.L','手掌与前臂.L','35 · 肩缝','视频补件 · 白色三角肩章','肩颈 · 挂领','31 · 肩部翻领']
O=[sel(x) for x in names]
s.frame_set(1); rest=[P(o) for o in O]
D=bpy.context.evaluated_depsgraph_get()
T=[];edge=[]
for o in O:
 if o==O[0]:T.append(None);edge.append([]);continue
 e=o.evaluated_get(D);Z=e.data.loop_triangles;F=np.empty((len(Z),3),'i');Z.foreach_get('vertices',F.ravel());T.append(F.tolist());edge.append(np.array([e.vertices[:]for e in o.data.edges]) if o in [O[2],O[5],O[8]]else [])
def leng(j,X):
 i,k=edge[j].T
 return np.linalg.norm(X[i]-X[k],axis=1)
def qc(t,l):
 s.frame_set(t);l=round(b["ShoulderSticky.L"],3)
 X=[None]+[P(o) for o in O[1:]];W=[o.evaluated_get(D).matrix_world.copy() for o in O]
 inv=W[0].inverted()
 trees=[BVHTree.FromObject(O[0],D)]+[BVHTree.FromPolygons((a@np.array(inv)[:3,:3].T*.001+np.array(inv)[:3,3]).tolist(),T[j],all_triangles=True)for j,a in enumerate(X)if j]
 R={}
 for i in [0,1]:
  for j in [2,3,4,5,6,8]:
   Z=trees[i].overlap(trees[j])
   if Z:R[str(i)+'-'+str(j)]=len(Z)
 return R

fc=next(c for c in bag.fcurves if 'ShoulderSticky.L' in c.data_path);print('FC',fc.data_path,flush=True)


from mathutils.kdtree import KDTree
more=sel('31 · 钴蓝')
s.frame_set(1)
Q=P(more)
buf=np.vstack([rest[2],rest[8],Q])
tree=KDTree(len(buf))
for i,pt in enumerate(buf):tree.insert(pt,i)
tree.balance()
L=np.array([(i,tree.find(pt)[1]) for i,pt in enumerate(rest[5]) if tree.find(pt)[2]<.05])
D0=np.array(rest[6]);D0-=D0.mean(0)
def step(f,full=False):
 if full:row=qc(f,0)
 else:s.frame_set(f);row=[]
 P1=P(O[2]);P2=P(O[5]);P3=P(O[8]);P4=P(more)
 delta=P2[L[:,0]]-np.vstack([P1,P3,P4])[L[:,1]]
 gap=float(np.linalg.norm(delta,axis=1).max())
 Y=P(O[6]);Y-=Y.mean(0);a,u,c=np.linalg.svd(D0.T@Y)
 imp=float(np.linalg.norm(D0@a@c-Y,axis=1).max())
 d=dict(bones=[[float(x)*1000 for x in B[n+'.L'].head]for n in ['UpperArm','Forearm','Wrist']],seamGap=gap,badgeDelta=imp,hits=row if full else None,bridge=float(np.linalg.norm(P2[148]-P2[153])))
 for j,X,name,k in [(2,P1,'sleeve',842),(5,P2,'seam',396),(8,P3,'collar',0)]:
  a=leng(j,rest[j]);q=leng(j,X)
  d[name]=[float(np.max(q-a)),float(np.max((q+1)/(a+1))),float(np.linalg.norm(np.maximum(q-a,0))),float(q[k])]
 return d
ref=json.loads((p/'more.json').read_text('utf8'))
times=list(range(720,777));assert len(L)==ref['seamPairs']
out=dict(seamPairs=len(L),source=source.name,sha256=sha,D=ref['D'])
q={}
for t in times:
 q[t]=step(t,True);print(t,q[t]['hits'],q[t]['sleeve'][0],q[t]['seam'][0],q[t]['seamGap'],flush=True)
out['E']=q
assert sha==hashlib.sha256(source.read_bytes()).hexdigest()
out['modifiers']={o.name:[(m.type,m.show_render,m.show_viewport)for m in o.modifiers]for o in O}
(p/(tag+'.json')).write_text(json.dumps(out,indent=1,ensure_ascii=False),'utf8')
