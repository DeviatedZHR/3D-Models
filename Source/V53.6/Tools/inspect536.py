"""Blender 5.3.1 independent read-only recheck. Run in background using -- path/to/master.blend.
No previous projects, UV indices, baked pose caches or external scripts are used."""
import bpy,sys,json,hashlib
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
C=bpy.context
file=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else next((Path(__file__).resolve().parents[1]/'Blender').glob('*.blend'))
if not bpy.app.background:raise RuntimeError("Background mode required to avoid changing an open project")
bpy.ops.wm.open_mainfile(filepath=str(file.resolve()),load_ui=False)
def get(o,dg):
 g=o.evaluated_get(dg);m=g.data;W=np.asarray(g.matrix_world,dtype=float)
 p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());p=p.astype(float)*1000@W[:3,:3].T+1000*W[:3,3]
 m.calc_loop_triangles()
 t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 ix,j=np.unique(t.ravel(),return_inverse=True)
 return p,t,BVHTree.FromPolygons(p[ix].tolist(),j.reshape(-1,3).tolist(),all_triangles=True)
def self_cross(p,t,g):
 z=np.array(g.overlap(g),int).reshape(-1,2)
 z=z[z[:,0]<z[:,1]]
 z=z[(t[z[:,0],:,None]!=t[z[:,1],None,:]).all((1,2))]
 l,h=t[z[:,0]],t[z[:,1]]
 return int((np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005).sum())
print(hashlib.sha256(file.read_bytes()).hexdigest())
for v in ['T1','U1']:
 sc=C.window.scene=next(s for s in bpy.data.scenes if s.get('trial')==v)
 obs={o.get('id524',o.get('id523','')):o for o in sc.objects if o.type=='MESH' and not o.get('surface53')}
 a='0937 0938 0939 0940 Dress 0973'.split();b=a+' 0943 0959 0960 0961 0963'.split()
 pairs=[('0972',i) for i in b]+[('Dress','0940'),('Dress','0973')]
 if v=='U1':pairs+=list(zip('0000 0954 0958 0958 0958'.split(),'0938 0939 0939 0937 0940'.split()))
 hit={n:0 for n in a};pen=0;peak=(0.,-1)
 for fr in range(172):
  sc.frame_set(fr);C.view_layer.update();dg=C.evaluated_depsgraph_get()
  data={n:get(obs[n],dg) for n in sorted({x for pair in pairs for x in pair})}
  for n in a:hit[n]+=self_cross(*data[n])
  for l,r in pairs:pen+=len(data[l][2].overlap(data[r][2]))
  p,t,g=data['0973']
  if not fr:E=np.unique(np.sort(np.c_[t.ravel(),np.roll(t,-1,axis=1).ravel()],axis=1),axis=0)
  length=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)
  if fr==0:L0=length
  peak=max(peak,(float(max(length/L0)),fr))
 print(v,'self',hit,'test pair hits',pen,'shorts',peak,flush=True)
 if v=='U1':assert not (pen or sum(hit.values())) and peak[0]<1.461

