from pathlib import Path
import sys,bpy,numpy as np,math,json,time,hashlib
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
path=next(Path('D:/model/V55.4/Blender').glob('*-M1.blend'))
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s
def obj(id):return next(o for o in s.objects if o.name.startswith('K2 / '+id+'.') or o.name=='K2 / '+id)
def evaluate(o):return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
def mesh(id):
 m=evaluate(obj(id));M=m.matrix_world;d=m.data
 verts=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',verts.ravel())
 verts=verts@np.array(M.to_3x3()).T+np.array(M.translation)
 return d,verts
def tree(id):
 d,v=mesh(id);return BVHTree.FromPolygons(v.tolist(),[p.vertices[:] for p in d.polygons],all_triangles=False)
def frame(f): s.frame_set(f);bpy.context.view_layer.update()
ids=['0937','0938','0939','0940','0941','0942','0943']
temp=Path('D:/model/V55.5/Temp/seam')
from collections import Counter
from mathutils.kdtree import KDTree
def analyze(f):
 frame(f)
 ts={k:tree(k) for k in ids}
 ms={k:mesh(k) for k in ids}
 print('frame',f)
 for i,j in [('0939','0943'),('0939','0940'),('0938','0940'),('0937','0943'),('0940','0943')]:
  a,v=ms[i];b,w=ms[j]
  common=matches(v,w)
  pair=ts[i].overlap(ts[j])
  mids=[(v[list(a.polygons[k].vertices)].mean(axis=0)+w[list(b.polygons[l].vertices)].mean(axis=0))/2 for k,l in pair]
  same=[(k,l) for k,l in pair if set(common.get(m,None)for m in a.polygons[k].vertices).intersection(b.polygons[l].vertices)]
  lft=[(k,l) for k,l in pair if (k,l) not in same]
  print(i,j,'matching',len(common),'olap',len(pair),'common',len(same),'other',len(lft),'bbox',np.round(np.array(mids).min(axis=0)*1000,1) if mids else None,np.round(np.array(mids).max(axis=0)*1000,1) if mids else None)
  if lft and i=='0939':
   verts=set(idx for k,l in lft for idx in a.polygons[k].vertices)
   rows=[]
   for idx in verts:
    p=v[idx]
    loc,n,idx2,dist=ts[j].find_nearest(p)
    displacement=1000.*np.dot((p-np.array(loc)),np.array(n))
    rows.append((idx,*np.round(p*1000,1),round(displacement,2),round(1000*ts['0943'].find_nearest(p)[3],2)))
   print('verts',np.array(rows,dtype=float))
def matches(v,w):
 d=KDTree(len(w))
 for k,p in enumerate(w): d.insert(p,k)
 d.balance()
 return {k:q[1] for k,p in enumerate(v) if(q:=d.find(p))[2]<.000001}
for f in [171,208,300]:analyze(f)
