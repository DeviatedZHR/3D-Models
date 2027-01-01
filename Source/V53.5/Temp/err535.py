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
for fi in [37,85,160]:
 sc.frame_set(fi)
 a=points(obj);q=points(head)[hi]
 aim=(q[np.floor(arc).astype('i')]+q[np.ceil(arc).astype('i')])*.5
 A=np.einsum('nk,nkij->nij',ws,b['M'][fi][idx])
 y=np.einsum('nij,nj->ni',A[:,:3,:3],p)+A[:,:3,3]
 for k in np.argsort(-np.linalg.norm(a-y,axis=1))[:5]:
  print(k,p[k],names[idx[k]],ws[k],a[k]-y[k])
 print('check',fi,'max',np.linalg.norm(a-y,axis=1).max(),'neck',np.linalg.norm(a[neck]-aim,axis=1).max(),flush=True)

