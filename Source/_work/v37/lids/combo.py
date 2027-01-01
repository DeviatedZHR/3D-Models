import bpy,sys,numpy as np,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v36/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1);bpy.context.view_layer.update()
O=s.objects;face=next(o for o in O if o.name.startswith('S_actor_endminf_face'))
K=face.data.shape_keys.key_blocks
def dump(o):
 print(o.name,o.type,[m.name for m in o.material_slots])
 if not o.data.shape_keys:return
 ke=o.data.shape_keys
 for i,k in enumerate(ke.key_blocks):print(i,k.name,round(k.value,3),k.vertex_group)
 if ke.animation_data:
  for fc in ke.animation_data.drivers:
   d=fc.driver
   print(fc.data_path,d.expression,' '.join(t.name+'='+str(t.targets[0].data_path) for t in d.variables))

from mathutils.bvhtree import BVHTree
ctl=bpy.data.objects.new('V37 ctrl',None);s.collection.objects.link(ctl)
for k in 'gazeX gazeY smile joy surprise puzzled focus blink'.split():ctl[k]=0.
apply=runpy.run_path(str(p/'apply.py'))['apply'];print(apply(s,ctl))
def tree(P,F):
 ix,inv=np.unique(F.ravel(),return_inverse=True)
 return BVHTree.FromPolygons(P[ix].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
def sample(ob):
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',X.ravel())
 R=np.array(e.matrix_world);return 1000*(X@R[:3,:3].T+R[:3,3])
face.modifiers[-1].levels=face.modifiers[-1].render_levels;bpy.context.view_layer.update()
me=face.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
T=np.empty((len(me.loop_triangles),3),'i');M=np.empty(len(T),'i')
me.loop_triangles.foreach_get('vertices',T.ravel());me.loop_triangles.foreach_get('material_index',M)
X=sample(face)
bands=[]
for i in [0,1,6]:
 f=T[M==i];q=X[f]
 bands.append(f[((np.abs(q[:,:,0])<78)&(q[:,:,1]<-18)&(q[:,:,2]>1474)&(q[:,:,2]<1538)).all(axis=1)])
print('bands',[b.shape for b in bands])
def check(i,x=0,y=0,b=0,j=0,u=0,f=0):
 ctl['gazeX']=float(x);ctl['gazeY']=float(y);ctl['blink']=float(b);ctl['joy']=float(j);ctl['surprise']=float(u);ctl['focus']=float(f)
 ctl.update_tag();bpy.context.view_layer.update()
 A=sample(face)
 tr=[tree(A,f)for f in bands]
 pairs=[len(tr[k].overlap(tr[l]))for k,l in [(0,1),(0,2),(1,2)]]
 X=A[np.unique(bands[1])];xc=X.mean(0)
 vals=[round(K[k].value,4)for k in [43,12,14,51,-2,-1]]
 print(i,x,y,b,j,u,f,vals,pairs,xc.round(2),flush=True)
 return pairs

cases=[]
for x,y in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(-1,1),(1,-1),(-1,-1),(1,1)]:
 for b in np.arange(9)/8:cases.append((x,y,b,0,0,0))
for x,y in [(0,0),(1,-1),(0,1),(1,1),(0,-1)]:
 for b in [0.,.5,.875,1.]:
  for j,u,f in [(0.,0.,1.),(1.,0.,0.),(0.,1.,0.)]:cases.append((x,y,b,j,u,f))
for x,y in [(1,-1),(0,-1),(1,1),(0,1),(1,0)]:
 for b in np.arange(1,9)/8:
  for j in [.25,.5,.75,1]:
   if (x,y)==(1,0) or (j!=1 or b not in [.5,.875,1.]):cases.append((x,y,b,j,0.,0.))
cases=[case for case in cases if .18<=case[2]*case[3]<=.83];cases.sort(key=lambda item: abs(.5-item[2]*item[3]))
err=[]
for i,q in enumerate(cases):
 n=check(i,*q)
 if any(n):err.append([i,list(q),n])
print('RESULT',len(cases),len(err),err[:5])
(p/'combo.json').write_text(json.dumps(dict(tested=len(cases),cases=cases,issues=err),ensure_ascii=False),'utf8')
