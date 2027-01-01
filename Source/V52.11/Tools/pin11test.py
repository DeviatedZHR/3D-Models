"""Test pin11 in memory on A3 only. No .blend saved."""
import bpy,numpy as np,sys, json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(R/'Tools'))
bpy.ops.wm.open_mainfile(filepath=str(next((R.parent/'V52.10/Blender').glob('*.blend')).resolve()),load_ui=False,use_scripts=False)
sc=bpy.context.window.scene=next(s for s in bpy.data.scenes if s['trial']=='A3')
sc.frame_set(1);bpy.context.view_layer.update()
o={o.get('id524',o.get('id523','')):o for o in sc.objects if o.type=='MESH'}
me=o['Metal'].data
from mathutils.bvhtree import BVHTree
import pin11
t=pin11._tags(me);q=pin11._get(me.vertices)
def contacts():
 me.calc_loop_triangles()
 p=pin11._get(me.vertices);f=np.array([tri.vertices[:]for tri in me.loop_triangles])
 b=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
 pairs=np.array(b.overlap(b));pairs=pairs[pairs[:,0]<pairs[:,1]]
 a,c=f[pairs[:,0]],f[pairs[:,1]]
 ok=~(a[:,:,None]==c[:,None,:]).any((1,2))
 d,count=np.unique(np.sort(np.stack([t[a[ok,0]],t[c[ok,0]]],axis=1),axis=1),axis=0,return_counts=True)
 return {str(i)+'-'+str(j):int(v)for (i,j),v in zip(d,count)}

def mesh(o,dg):
 ob=o.evaluated_get(dg);m=ob.data
 w=np.array(ob.matrix_world)
 p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
 return p@w[:3,:3].T+w[:3,3],m
def tree(p,m):
 m.calc_loop_triangles()
 f=np.empty((len(m.loop_triangles),3),'i')
 m.loop_triangles.foreach_get('vertices',f.ravel())
 return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def frames():
 out={}
 for f in range(171):
  sc.frame_set(f);bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get()
  p,m=mesh(o['Metal'],dg)
  b=tree(p,m);lo,hi=p.min(0),p.max(0)
  for k,ob in o.items():
   if k in ['Metal','Seat','Pin']:continue
   v,z=mesh(ob,dg)
   if np.any(v.min(0)>hi) or np.any(v.max(0)<lo):continue
   pair=b.overlap(tree(v,z))
   if pair:out[str(f)+'/'+k]=len(pair)
  if f%30==0:print(sc.name,f,flush=True)
 return out
before=contacts()
pre=frames()
sc.frame_set(1);bpy.context.view_layer.update()
res=pin11.apply(o)
after=contacts()
post=frames()
report=dict(test='Isolated B upper arc applied to the V52.10 A3 scene. Every integer frame 0 through 170. Metal versus all meshes except Seat and Pin. No clothing solver.',before=before,after=after,pre=pre,post=post,projection=res)
(R/'Temp/pin11_probe.json').write_text(json.dumps(report),encoding='utf8')
print('pre',pre,'post',post,'gains',set(after)-set(before),'losses',set(before)-set(after))
assert set(before)==set(after)
assert not set(post)-set(pre)

