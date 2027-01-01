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
print('raw scene hits',hits)
# Only a noncoplanar shared edge with BOTH exact anchor pairs can be a sewn adjacency.
sewn=[]
anchor=np.load(D/'Audit/Motion/mapping.npz')['anchors975']
for key in list(hits):
 k,v=key.split(' / ')
 if (k,v)!=(gam(975),gam(946)):continue
 for left,right in trees[k].overlap(trees[v]):
  a=faces[k][left];b2=faces[v][right]
  links=[(int(i),int(j)) for i,r,j in anchor if r==946 and i in a and j in b2 and np.array_equal(positions[k][i],positions[v][j])]
  if len(links)!=2:continue
  def nrm(pts):
   a,b,c=pts.astype(float);n=np.cross(b-a,c-a);return n/np.linalg.norm(n)
  sine=float(np.linalg.norm(np.cross(nrm(positions[k][a]),nrm(positions[v][b2]))))
  if sine<1.e-4:continue
  sewn.append(dict(objects=key,faces=[left,right],exact_shared_edge=links,sine=sine))
  hits[key]-=1
 if hits[key]==0:del hits[key]
print('anchored edge',sewn)
loops={}
for label,a,e in [('top_chain',0,4934),('eye_A',4934,5093),('eye_B',5295,5440)]:
 v=positions[gam(953)][a:e]; v=v if a else v[(v[:,2]>1.10)&(v[:,1]>0)]
 loops[label]=round(min(trees[gam(940)].find_nearest(x.tolist())[3]for x in v)*1000,4)
archive={};rec={}
for name,link in TS.items():
 sk=gam(b['extras'][name]['source']);source=obj[sk]
 w=np.zeros((len(source.data.vertices),len(source.vertex_groups)))
 for v in source.data.vertices:
  for group in v.groups:w[v.index,group.group]=group.weight
 tri=faces[sk][link[:,0].astype('i')]
 if (D.parent/'V51.1/Temp/tri.npz').is_file():
  with np.load(D.parent/'V51.1/Temp/tri.npz')as f:assert np.array_equal(f[sk[-4:]],faces[sk])
 full=np.einsum('nki,nk->ni',w[tri],link[:,1:])
 full=np.maximum(0.,full);full/=full.sum(1)[:,None]
 count=int((full>0).sum(axis=1).max());ids=np.argsort(-full,axis=1)[:,:count];amount=np.take_along_axis(full,ids,axis=1)
 archive[name+'_ids']=ids.astype('i');archive[name+'_weights']=amount.astype('f');archive[name+'_group_names']=np.array([a.name for a in source.vertex_groups])
 loss=amount[:,4:].sum(1)
 rec[name]=dict(source=sk,max_influences=count,count_over_4=int((loss>1e-6).sum()),loss_max=float(max(loss)),loss_mean=float(np.mean(loss)))
 assert abs(float(max(loss))-b['extras'][name]['max_dropped_weight'])<.00001
 np.testing.assert_allclose(amount.sum(1),1.,atol=1e-6)
np.savez_compressed(D/'Mapping/trim-full.npz',**archive)
external=[i.name for i in bpy.data.images if i.users and i.source=='FILE' and not i.packed_file]
out=dict(blend=sha(path),blender=bpy.app.version_string,meshes=len(obj),frame=sc.frame_current,max_error_mm=max(diff.values()),core_pairs=len(mainpairs),extra_pairs=len(extra),distinct_trim_pairs=len(pairs),sewn_edge_contacts=sewn,crossings=hits,chain_vertex_min_mm=loops,packed=len(b['packed']),linked_libraries=len(bpy.data.libraries),unpacked_images=external,full_weight_inputs=rec)
print('RESULT',str(out)[:595])
(D/'Audit/reopened.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),'utf8')
assert not hits and not external and not out['linked_libraries']

