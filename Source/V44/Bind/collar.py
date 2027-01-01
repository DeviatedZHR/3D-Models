"""V44 local contact at the two edge darts of the PMX stand collar.
Builds one reversible rest-space key, never reprojects the whole garment.
"""
import bpy, numpy as np, json, sys
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).resolve().parent;prev=p.parents[1]/'V43'
def world(ob):
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.asarray(e.matrix_world)
 a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 return (a@M[:3,:3].T+M[:3,3]).astype('f')
def add(s,G=True):
 s.frame_set(1)
 o=s.objects['Game_0947' if G else '31 · 立领与挂颈胸片']
 keyname='44 · 立领 | 两侧回折边'
 if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
 assert keyname not in o.data.shape_keys.key_blocks
 key=o.shape_key_add(name=keyname,from_mix=False)
 if G:
  skin=s.objects['Game_0559'];surf=BVHTree.FromPolygons(world(skin),[f.vertices[:] for f in skin.data.polygons])
  x=world(o)
  dy=np.zeros_like(x)
  for j,k,w,h in [(81,80,.62,.95),(82,83,.50,1.2),(159,157,.50,1.2),(80,80,0,2.5),(160,160,0,2.5),(78,78,0,2.9),(79,79,0,4.6),(164,164,0,3.2),(165,165,0,6.0),(83,83,0,6.0),(157,157,0,6.0)]:
   v=x[j]+(x[k]-x[j])*w
   a,n,_,d=surf.find_nearest(v)
   dy[j]=(np.array(a)-v)*(1-h*.001/d)+v-x[j]
  # Isolated single-triangle selvedge tabs at the neck. Turn their tips
  # toward the seam tangent while preserving triangle area and the PMX UV.
  for j,k,cover in [(86,94,.40),(87,93,.72),(88,92,.52),(171,172,.52)]:
   if j==171:
    k=int(np.argmin(np.linalg.norm(x-x[92]*np.array([-1.,1.,1.]),axis=1)))
   dy[j]=(x[k]-x[j])*np.array([cover,.26,.34])
  np.save(p/'collar-bind.npy',dy)
 else:dy=np.load(p/'collar-bind.npy')
 for j in np.flatnonzero(np.any(dy,1)):key.data[j].co+=__import__('mathutils').Vector(dy[j])
 key.value=1
 bpy.context.view_layer.update()
 return key
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=str(next(prev.glob('*游戏运行版.blend'))),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('40'))
 o=s.objects['Game_0947'];key=add(s)
 frames=np.r_[1,701:1277,1301:1398].astype('i')
 active=world(o)
 dd=np.zeros((len(frames),len(active),3),'f')
 for i,f in enumerate(frames):
  s.frame_set(int(f));key.value=0;bpy.context.view_layer.update();a=world(o)
  key.value=1;bpy.context.view_layer.update();b=world(o)
  dd[i]=b-a
  if i%100==0:print(f,np.max(abs(dd[i])),flush=True)
 np.savez_compressed(p/'collar.npz',frames=frames,Game_0947=dd)


