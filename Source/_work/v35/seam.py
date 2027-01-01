import bpy,bmesh,runpy,json,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from pathlib import Path
v=Path(__file__).resolve().parent
def apply(s):
 r=v.parent/'v34'
 D=np.load(r/'final.npz');n=json.loads((r/'final.json').read_text('utf8'))['names'][2]
 def get(i):
  ob=s.objects[n[i]];P=D[n[i]];F=D[n[i]+'_F']
  _,idx,rev=np.unique(P.round(3),axis=0,return_index=True,return_inverse=True)
  f=rev.reshape(-1)[F]
  e,c=np.unique(np.sort(np.vstack((f[:,:2],f[:,1:],f[:,[2,0]])),axis=1),axis=0,return_counts=True)
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());Q=np.array([ev.matrix_world@x.co for x in ev.data.vertices])
  assert len(Q)==len(P)
  return P[idx],Q[idx],idx,e,c
 Pts=[];tris=[];ids={};src=[];edges={};refs={};counters={}
 for k in (3,4,5,6,12):refs[k]=get(k)
 def id(k,i):
  if (k,i) not in ids:
   ids[k,i]=len(Pts);Pts.append(refs[k][1][i]);src.append((k,refs[k][2][i]))
  return ids[k,i]
 for k,l in [(3,4),(3,5),(3,6),(4,6),(5,6),(3,12)]:
  P,Q,I,E,M=refs[k];A,B,J,F,W=refs[l]
  kd=KDTree(len(A))
  for j,x in enumerate(A):kd.insert(x,j)
  kd.balance()
  y,idx,d=zip(*[kd.find(x) for x in P]);adj={tuple(ed):nc for ed,nc in zip(F,W)}
  cnt=0
  for aa,cc in zip(E,M):
   a,c=aa;b=idx[a];e=idx[c]
   if max(d[a],d[c])>.65 or b==e or not adj.get(tuple(sorted((b,e))),0):continue
   if cc!=1 and adj[tuple(sorted((b,e)))]!=1:continue
   # End the yoke seam at the metal brooch mount, where the front edge folds back on itself.
   mid=(P[a]+P[c])/2
   if abs(mid[0])<13 and mid[1]<-90:continue
   ia,ib,ic,ie=id(k,a),id(l,b),id(k,c),id(l,e)
   if np.linalg.norm(Q[a]-B[e])<np.linalg.norm(B[b]-Q[c]):
    tris.extend([(ia,ib,ie),(ie,ic,ia)])
   else:tris.extend([(ia,ib,ic),(ib,ie,ic)])
   cnt+=1
   for pair in [(ia,ib),(ic,ie)]:
    t=tuple(sorted(pair));edges[t]=edges.get(t,0)+1
  counters[str((k,l))]=cnt
 # Fill three-way seam junctions
 ends=[x for x in edges if edges[x]==1]
 for a,b in ends:
  for c,d in ends:
   if b==c and (a,d) in ends:tris.append((a,b,d))
 mesh=bpy.data.meshes.new('V35 · 回接肩缝')
 mesh.from_pydata([tuple(x)for x in Pts],[],tris);mesh.update()
 obj=bpy.data.objects.new('35 · 肩缝 · 肩袖与开襟内侧衔接',mesh)
 s.objects[n[6]].users_collection[0].objects.link(obj)
 m=runpy.run_path(str(v/'layer.py'))['cloth']('肩缝',(.009,.015,.063));m.name='35 · 肩缝 / 藏蓝衬布'
 obj.data.materials.append(m)
 for j,(k,i) in enumerate(src):
  donor=s.objects[n[k]]
  for g in donor.data.vertices[i].groups:
   name=donor.vertex_groups[g.group].name
   r=obj.vertex_groups.get(name)or obj.vertex_groups.new(name=name)
   r.add([j],g.weight,'REPLACE')
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 uv=bm.loops.layers.uv.new('衔接带')
 for f in bm.faces:
  for l in f.loops:
   x,y,z=l.vert.co;l[uv].uv=(.5+x*3.2,.5+y*1.9+(z-1.30)*2.3)
 bm.to_mesh(mesh);bm.free();mesh.update()
 obj['V35']='根据原裁片的同位边连接，保留两端来源权重，静态姿态。正式绑定时与服装共同重映射。'
 bpy.context.view_layer.update()
 return dict(edges=counters,vertices=len(Pts),faces=len(tris),name=obj.name)
