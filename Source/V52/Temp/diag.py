"""Independent evaluation of the saved V52 scene and export of unclipped trim influences for future fitting."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,sys
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1]; path=D/'Blender/V52-基石少女.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
b=read(D/'Audit/build.json'); assert sha(path)==b['sha256']
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
sc=bpy.context.scene; sc.frame_set(1);bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
Q=dict(np.load(D/'Fit/fit-V52.npz'));TS={}
for pack in ['inner','trims']:
 t=dict(np.load(D/'Trim'/(pack+'.npz')))
 for k in t:
  if k.endswith('_p'):
   name='V52.'+k[:-2];Q[name]=t[k];TS[name]=t[k[:-2]+'_target']
assert len(Q)==146 and len(TS)==18
obj={o.name:o for o in sc.objects if o.type=='MESH' and o.name in Q}
assert obj.keys()==Q.keys()
assert len(sc.objects['Keystone'].data.bones)==156
positions={};trees={};faces={};diff={}
def gam(i):return f'Game_{i:04d}'
for k,o in obj.items():
 a=o.evaluated_get(dg);m=a.data;w=np.array(a.matrix_world);p=np.zeros((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
 pts=p@w[:3,:3].T+w[:3,3];positions[k]=pts
 diff[k]=float(np.max(np.linalg.norm(pts-Q[k],axis=1))*1000)
 m.calc_loop_triangles();f=np.zeros((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 faces[k]=f;trees[k]=BVHTree.FromPolygons(pts.tolist(),f.tolist(),all_triangles=True)
assert max(diff.values())<.001
T=read(D/'Fit/static-geometry.json')
mainpairs=[(gam(i),gam(972))for i in T['core_body_vs']]+[(gam(a),gam(b))for a,b in T['core_between']]
extra=[(gam(i),gam(j)) for i,j in [(935,972),(936,972),(940,952),(946,952),(940,953)]]
known=[k for k in obj if k not in TS];pairs=[]
for x in TS:
 pairs.extend((x,y)for y in known);known.append(x)
hits={' / '.join([k,v]):len(u) for k,v in mainpairs+extra+pairs if (u:=trees[k].overlap(trees[v]))}
print('scene hits',hits)
k,v=gam(975),gam(946)
for i,j in trees[k].overlap(trees[v]):
 for r,tri,s in [(k,i,v),(v,j,k)]:
  inds=faces[r][tri]
  print(r,tri,inds,positions[r][inds]*1000)
  print("base",Q[r][inds]*1000)
  print("diff mm",(positions[r][inds]-Q[r][inds])*1000)
  print('adj',[trees[s].find_nearest(a.tolist())[3]*1000 for a in positions[r][inds]])
print("exact",len(BVHTree.FromPolygons(Q[k].tolist(),faces[k].tolist(),all_triangles=True).overlap(BVHTree.FromPolygons(Q[v].tolist(),faces[v].tolist(),all_triangles=True))))

