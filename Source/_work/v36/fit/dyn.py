from pathlib import Path
import bpy,numpy as np,sys,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
p=Path(__file__).resolve().parent
a=sys.argv[sys.argv.index('--')+1:]
b=next(x for x in [p.parent/((a[0] if a else 'draft')+'.blend'),p.parent/'master.blend'] if x.exists())
bpy.ops.wm.open_mainfile(filepath=str(b),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
Os=[s.objects[x] for x in ['肩颈 · 挂领内侧','31 · 立领与挂颈胸片','31 · 挂领刺绣与内扣']]
for o in Os:
 print(o.name,[(m.type,getattr(m,'use_deform_preserve_volume',None))for m in o.modifiers], [g.name for g in o.vertex_groups])
def pts(o):
 v=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',v.ravel());mat=np.array(o.matrix_world);return (v@mat[:3,:3].T+mat[:3,3])*1000
def wt(o,i):
 return {o.vertex_groups[g.group].name:round(g.weight,3) for g in o.data.vertices[i].groups if g.weight>1e-4}
for j in range(12):
 print(j,pts(Os[0])[56*j].round(1),wt(Os[0],56*j),wt(Os[0],56*j+14))
def main():
 first=None
 for fr in (1,25,55,85,123,191,221,245,259,273,291,325,345):
  s.frame_set(fr);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
  E=[o.evaluated_get(deps) for o in Os]
  P=[pts(o)for o in E]
  if first is None:
   first=P;F=[np.array([f.vertices[:] for f in o.data.loop_triangles])for o in E];print('norm',E[0].data.vertices[0].normal)
  T=[BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)for v,f in zip(P,F)]
  for j in [1,2]:
   I=T[j].overlap(T[0]);ds=[]
   for i,q in enumerate(P[j]):
    x,n,ii,d=T[0].find_nearest(q);ds.append(d*np.sign((Vector(q)-x).dot(n)))
   ds=np.array(ds)
   if fr==1:print('sign',np.percentile(ds,[0,10,50,90,100]))
   if np.median(ds)<0:ds=-ds
   k=ds.argmin()
   print(fr,j,'pairs',len(I),'min',round(ds[k],3),'viol',sum(ds<0),'idx',k,first[j][k].round(1),wt(Os[j],int(k)) if ds[k]<0 else '')
   if I:
    x=first[j][F[j][np.array(I)[:,0]]].mean(1);print('A-area',x.min(0).round(1),x.max(0).round(1))
main()
