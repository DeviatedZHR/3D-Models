"""Additional first-hit audit on the same detailed camera and lighting samples."""
from pathlib import Path
import sys,bpy,runpy,json,numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
mod=runpy.run_path(str(p/'frames.py'))
out=mod['out'];cams=json.loads((out/'camera_extra.json').read_text('utf8'))
def unit(x):return x/max(np.linalg.norm(x),1.e-12)
def geometry(o,dg):
 e=o.evaluated_get(dg);m=e.data
 a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel())
 r=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',r.ravel())
 W=np.array(e.matrix_world)
 return 1000*(a@W[:3,:3].T+W[:3,3]),r
for k in sys.argv[-1]:
 s=mod['load'](k)
 meshes=[o for o in s.objects if o.type=='MESH'and not o.hide_render and o.visible_get() and o.visible_camera]
 main=next(o for o in meshes if o.get('Source',o.name).startswith('31 · 挂颈内裙'))
 print('MASK',k,main.name,[(m.name,m.show_viewport,m.show_render,getattr(m,'levels',None),getattr(m,'render_levels',None))for m in main.modifiers],flush=True)
 meshes.remove(main);meshes.insert(0,main)
 for fi,cam in cams.items():
  dg=bpy.context.evaluated_depsgraph_get()
  s.frame_set(int(fi));bpy.context.view_layer.update()
  X,F=zip(*(geometry(o,dg)for o in meshes));m=np.cumsum([0]+[len(x)for x in X])
  tree=BVHTree.FromPolygons(np.vstack(X).tolist(),np.vstack([r+i for i,r in zip(m,F)]).tolist(),all_triangles=True)
  origin=np.array(cam['target'])*1000;axis=unit(np.array(cam['position'])*1000-origin);up=np.array(cam['up']);basis=np.stack([unit(np.cross(up,axis)),-up],axis=1)
  scale=cam['width']/(1000*cam['height_m']);center=cam['width']*.5
  pixels=np.stack(np.meshgrid(np.arange(0,1024,2),np.arange(305,792,2)),-1).reshape(-1,2)
  origins=(pixels+.5-center)/scale@basis.T+origin+axis*2700
  rows=[]
  for (x,y),ray in zip(pixels,origins):
   loc,norm,i,d=tree.ray_cast(ray.tolist(),(-axis).tolist(),4000.)
   if i is not None and i<len(F[0]):rows.append((x,y,i,np.dot(norm,axis),d))
  rows=np.array(rows)
  print(k,fi,'samples',len(rows), 'backface%', round(100*(rows[:,3]<0).mean(),2),flush=True)
  np.save(p/f'{k}_{fi}.npy',rows)
  del tree

