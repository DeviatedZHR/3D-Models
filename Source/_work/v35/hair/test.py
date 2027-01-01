from pathlib import Path
import bpy,numpy as np,json,sys,runpy
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
v=p.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(v/'v34/master.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True)
print(runpy.run_path(str(p/'apply.py'))['apply'](s),flush=True)
o=next(o for o in s.objects if o.name.startswith('银发 · 11 主体'))
for m in o.modifiers:
 if m.type=='SUBSURF':m.levels=m.render_levels
 m.show_viewport=m.show_render
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
ob=o.evaluated_get(dg);me=ob.to_mesh();X=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',X.ravel());F=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',F.ravel());W=np.array(ob.matrix_world)
X=1000.*(X@W[:3,:3].T+W[:3,3]);ob.to_mesh_clear()
a=np.load(v/'v34/final.npz')
def tree(X,F):return BVHTree.FromPolygons(X.tolist(),F.tolist(),all_triangles=True)
T=tree(X,F);scope={}
for k in a.files[2::2]:
 Q=a[k]
 if Q[:,2].max()<1370:continue
 B=tree(Q,a[k+'_F']);pairs=T.overlap(B);scope[k]=len(pairs)
 if len(pairs):print(k,len(pairs),np.mean(X[F[[i for i,j in pairs]]],axis=(0,1)))
i,j=np.array([(i,j)for i,j in T.overlap(T) if i<j]).T
touch=np.any(F[i,:,None]==F[j,None,:],(1,2));i,j=i[~touch],j[~touch];print('self',len(i),flush=True)
b=a[a.files[0]]
def norm(A):return A/np.linalg.norm(A,axis=1).clip(1e-10)[:,None]
def normal(A):return np.cross(A[F[:,1]]-A[F[:,0]],A[F[:,2]]-A[F[:,0]])
N0=normal(b);N1=normal(X);good=np.linalg.norm(N0,axis=1)>1e-7;cc=(norm(N0)*norm(N1)).sum(1);rr=np.linalg.norm(N1,axis=1)/np.maximum(1e-12,np.linalg.norm(N0,axis=1))
m=dict(self_pairs=int(len(i)),contacts=scope,normals=float(cc[good].min()),area_ratio=[float(rr[good].min()),float(rr[good].max())])
print(m,flush=True)
np.savez(p/'post.npz',X=X,F=F,ii=i,jj=j)
(p/'check.json').write_text(json.dumps(m,ensure_ascii=False,indent=1),'utf8')
