import sys,bpy,json,math,numpy as np,runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
v=p.parents[1]/'v395'
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(v/'approved.blend'),load_ui=False,use_scripts=False)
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
s.frame_set(701); rest=[P(o) for o in O]
D=bpy.context.evaluated_depsgraph_get()
T=[];edge=[]
for o in O:
 e=o.evaluated_get(D);Z=e.data.loop_triangles;F=np.empty((len(Z),3),'i');Z.foreach_get('vertices',F.ravel());T.append(F.tolist());edge.append(np.array([e.vertices[:]for e in o.data.edges]) if o in [O[2],O[5],O[8]]else [])
def leng(j,X):
 i,k=edge[j].T
 return np.linalg.norm(X[i]-X[k],axis=1)
def update(t,l):
 b['ShoulderSticky.L']=float(l)
 r.update_tag();s.frame_set(t);bpy.context.view_layer.update()
def qc(t,l):
 s.frame_set(t);l=round(b["ShoulderSticky.L"],3)
 X=[P(o) for o in O];W=[o.evaluated_get(D).matrix_world.copy() for o in O]
 if (W[0]-W[1]).magnitude if False else False: pass
 inv=W[0].inverted()
 trees=[BVHTree.FromObject(O[0],D)]+[BVHTree.FromPolygons((a@np.array(inv)[:3,:3].T*.001+np.array(inv)[:3,3]).tolist(),T[j],all_triangles=True)for j,a in enumerate(X)if j]
 R={}
 for i in [0,1]:
  for j in [2,3,4,5,6,8]:
   Z=trees[i].overlap(trees[j])
   if Z:
    R[str(i)+'-'+str(j)]=len(Z)
    if j==2 and i==0:
     idx=np.unique([v for _,k in Z for v in T[j][k]]);U=X[j][idx];H=X[6]
     print('hit',t,l,idx.tolist()[:20],U.min(0).round(),U.max(0).round(),(np.linalg.norm(U[:,None]-H[None],axis=2)).min().round(),flush=True)
 E={}
 for j in [2,5,8]:
  a=leng(j,rest[j]);q=leng(j,X[j]);E[j]=[round(float(np.max((q+1)/(a+1))),2),round(float(np.max(q-a)),2)]
 line=np.linalg.norm(X[5][148]-X[5][153]);Dlt=np.linalg.norm(np.array(B['Wrist.L'].head)-np.array(B['IK-Wrist.L'].head))*1000
 return [l,xyz(B['UpperArm.L'].head),xyz(B['UpperArm.L'].tail),xyz(B['Wrist.L'].head),R,E,round(float(line),2),round(float(Dlt),3)]

fc=next(c for c in bag.fcurves if 'ShoulderSticky.L' in c.data_path);print('FC',fc.data_path,flush=True)
A=np.empty((len(fc.keyframe_points),2),'f');fc.keyframe_points.foreach_get('co',A.ravel());TT=A.copy();data={}
for j in [.16,.19,.22]:
 TT[:,1]=A[:,1]+(1-A[:,1])*j;fc.keyframe_points.foreach_set('co',TT.ravel());fc.update();ac.update_tag();r.update_tag()
 lines={}
 for t in list(range(729,755,2))+[750,740]:
  lines[t]=qc(t,0)
 print(j,{k:[a[0],a[1],a[4],a[5][2]]for k,a in lines.items()},flush=True);data[j]=lines
 (p/'slim.json').write_text(json.dumps(data,indent=2),'utf8')
