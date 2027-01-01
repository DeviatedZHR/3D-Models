"""Extract the actual armature transforms of S1 in world space.
Run in a dedicated Blender background process. No .blend is saved.
"""
from pathlib import Path
import numpy as np,sys,bpy
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
V=root.parent/'V53.3'
bpy.ops.wm.open_mainfile(filepath=str(V/'Blender/V53.3-基石少女.blend'))
sc=next(s for s in bpy.data.scenes if s.get('trial')=='S1')
bpy.context.window.scene=sc
sc.frame_set(0);bpy.context.view_layer.update()
ar=next(o for o in sc.objects if o.type=='ARMATURE')
body=next(o for o in sc.objects if o.name.endswith(' / 0972'))
print('ARM',ar.matrix_world,body.matrix_world,'mods',[(m.type,getattr(m,'use_deform_preserve_volume',None)) for m in body.modifiers],flush=True)

d=np.load(root/'Temp/rig.npz')
b=np.load(root/'Temp/bones.npz')
names,idx,ws,f,p,bind,hi,arc,neck=(d[k] for k in ('names','idx','ws','f','p','p_bind','head_indices','head_arc','neck'))
from mathutils.bvhtree import BVHTree
import json,hashlib
# Add exactly the independently approved thigh change in rest space.
delta=np.load(root/'Temp/body.npy')-np.load(V.parent/'V53.4/Temp/result.npz')['p']
assert np.all(delta[p[:,2]>900.]==0)
bind+=delta;p+=delta
m=bpy.data.meshes.new('test')
m.from_pydata((bind/1000).tolist(),[],f.tolist())
obj=bpy.data.objects.new('test',m)
sc.collection.objects.link(obj)
groups=[obj.vertex_groups.new(name=str(k))for k in names]
for v,(l,w)in enumerate(zip(idx,ws)):
 for i,weight in zip(l,w):
  if weight>0:groups[i].add([v],float(weight),'REPLACE')
mod=obj.modifiers.new('test','ARMATURE');mod.object=ar;mod.use_deform_preserve_volume=False
head=next(o for o in sc.objects if o.name.endswith(' / 0009'))
def points(o):
 v=np.zeros((len(o.data.vertices),3),'f')
 o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',v.ravel())
 return v.astype('d')*1000
rows=[]
edges=np.unique(np.sort(np.column_stack((f.ravel(),np.roll(f,1,axis=1).ravel())),axis=1),axis=0)
def lengths(a):return np.linalg.norm(a[edges[:,0]]-a[edges[:,1]],axis=1)
start=lengths(p)
for fi in range(172):
 sc.frame_set(fi)
 a=points(obj);q=points(head)[hi]
 aim=(q[np.floor(arc).astype('i')]+q[np.ceil(arc).astype('i')])*.5
 A=np.einsum('nk,nkij->nij',ws,b['M'][fi][idx])
 exact=np.einsum('nk,nkij->nij',ws,(b['M'][fi]@b['bind'])[idx])
 exactY=np.einsum('nij,nj->ni',exact[:,:3,:3],bind)+exact[:,:3,3]
 y=np.einsum('nij,nj->ni',A[:,:3,:3],p)+A[:,:3,3]

 tree=BVHTree.FromPolygons(a.tolist(),f.tolist(),all_triangles=True)
 pairs=np.array(tree.overlap(tree),dtype='i').reshape(-1,2)
 pairs=pairs[pairs[:,0]<pairs[:,1]]
 hits=pairs[np.all(f[pairs[:,0],:,None]!=f[pairs[:,1],None,:],axis=(1,2))]
 rho=lengths(a)/start
 rows.append(dict(frame=fi,LBS_max_mm=float(np.linalg.norm(a-exactY,axis=1).max()),F0_mixture_approx_max_mm=float(np.linalg.norm(a-y,axis=1).max()),
      neck_to_head_max_mm=float(np.linalg.norm(a[neck]-aim,axis=1).max()),
      self_pairs=len(hits),edge_ratio_min=float(rho.min()),edge_ratio_max=float(rho.max()),
      edge_ratio_p99=float(np.percentile(rho,99))))
 if fi%24==0:print('rig audit',rows[-1],flush=True)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
report=dict(mode='S1 Armature modifier with p_bind and independently frozen thigh positions. The X1 20-point neck rim follows all 16 corners of the lower head boundary (0009), with an extra midpoint on 4 long edges. Body self-pairs via BVHTree, excluding shared vertex pairs. Edge ratios relative to F000. LBS discrepancy measures Blender versus per-bone (M[frame] @ bind) applied to p_bind in mm. F0_mixture_approx instead applies the F0-relative transform M to the initial weighted positions. The two methods differ slightly for the mixed head and neck weights because the head is pre-scaled at F0.',
     rig_sha=sha(root/'Temp/rig.npz'),body_sha=sha(root/'Temp/body.npy'),bones_sha=sha(root/'Temp/bones.npz'),
     influences=int(ws.shape[1]),bones_total=len(names),bones_used=len(np.unique(idx[ws>0])),
     self_pairs_sum=sum(r['self_pairs']for r in rows),
     edge_ratio_max=max(r['edge_ratio_max'] for r in rows),edge_ratio_min=min(r['edge_ratio_min'] for r in rows),
     neck_to_head_max_mm=max(r['neck_to_head_max_mm'] for r in rows),
     F0_mixture_approx_max_mm=max(r['F0_mixture_approx_max_mm']for r in rows),max_LBS_error_mm=max(r['LBS_max_mm']for r in rows),frames=rows)
print('rig done',{k:v for k,v in report.items()if k!='frames'},flush=True)
(root/'Audit/rig535.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8')

