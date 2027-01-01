from pathlib import Path
import bpy,numpy as np,sys,json
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'Tools'),str(R.parent/'V52.8/Tools')]
import rig,validate,forge
rig.load(next((R.parent/'V52.9/Blender').glob('*.blend')))
sc=bpy.context.window.scene=next(s for s in bpy.data.scenes if s['trial']=='E2')
C=bpy.context
sc.frame_set(0);C.view_layer.update()
objects={validate.getid(o):o for o in sc.objects if o.type=='MESH'}
ob=objects['Metal'];me=ob.data;tags=forge.labels(me)
np.set_printoptions(suppress=True,precision=3)
v=np.array([i.co[:] for i in me.vertices])*[1000,-1000,1000]
if 'probe'in sys.argv:
 print(me.shape_keys,ob.matrix_world)
 for k in np.unique(tags):
  t=v[tags==k]
  print('label',k,len(t),t.min(0),t.max(0))
  if k in [1,2]:
   q=t.reshape(-1,160,3)
   print('rows',np.hstack((q[:,0],q[:,19],q[:,40],q[:,140])))
  if k in [4,5,6,7,13]:print('rows',t[::9])
 sys.exit(0)
from mathutils.bvhtree import BVHTree
import pin10,links
def selfmesh():
 me.calc_loop_triangles();f=np.array([i.vertices[:]for i in me.loop_triangles])
 p=pin10._get(me.vertices)
 b=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
 pairs=np.array(b.overlap(b));pairs=pairs[pairs[:,0]<pairs[:,1]]
 a,c=f[pairs[:,0]],f[pairs[:,1]]
 ok=~(a[:,:,None]==c[:,None,:]).any((1,2))
 d,count=np.unique(np.sort(np.stack([tags[a[ok,0]],tags[c[ok,0]]],axis=1),axis=1),axis=0,return_counts=True)
 return {str(i)+'-'+str(j):int(q)for (i,j),q in zip(d,count)}
import hashlib
def digest(o):
 return hashlib.sha256(pin10._get(o.data.vertices).astype('<f8').tobytes()).hexdigest()
def mesh_ids():
 return {n:digest(objects[n]) for n in ('0948','0949','0950','Seat','Pin')}
def topo(m):
 out=hashlib.sha256()
 for source,k,n,typ in [(m.loops,'vertex_index',1,'i'),(m.polygons,'loop_start',1,'i'),(m.polygons,'material_index',1,'i')]+[(layer.data,'uv',2,'f')for layer in m.uv_layers]:
  a=np.empty(n*len(source),dtype=typ);source.foreach_get(k,a);out.update(a.tobytes())
 return out.hexdigest()
ref_hash=mesh_ids()
t0=topo(me)
out=dict(test='Only pin10 on an unsaved V52.9 E2 copy, A-pose F0 and frames F1..109. Does not cover other V52.10 changes.',solver=bpy.app.version_string,source_sha256=hashlib.sha256(next((R.parent/'V52.9/Blender').glob('*.blend')).read_bytes()).hexdigest(),code_sha256=hashlib.sha256((R/'Tools/pin10.py').read_bytes()).hexdigest())
out['pre_contacts']=selfmesh()
out['joint_pre']=links.joints(sc)
out['projection']=pin10.apply(objects)
C.view_layer.update()
out['post_contacts']=selfmesh()
out['joint_post']=links.joints(sc)
out['retained_geometry']=mesh_ids()
assert out['retained_geometry']==ref_hash
out['topology_uv_material_indices']=topo(me)
assert t0==out['topology_uv_material_indices']
out['retained_H0_hoop_mm']=float(abs(pin10._get(me.vertices)[tags==0]-v[tags==0]).max())
assert out['retained_H0_hoop_mm']==0
assert set(out['post_contacts'])==set(out['pre_contacts'])
assert all(v>0 for v in out['joint_post'].values())
out['note']='Intra-metal intersections include pre-existing assembly overlaps and old self contacts. Reference wing ends and crown digitised manually. Approximate photo plane, not a 3-D survey.'
out['reference']={'frame_s':5.483,'left_tip':[350,1348],'right_tip':[654,1317],'crown':[492,1217],'tongue':[509,1423],'ring_5pct_approx':{'outer':[54,55],'inner':[29,31]}}
out['test_frames']={}
out['projection_check']=None
for frame in range(110):
 sc.frame_set(frame);C.view_layer.update();dg=C.evaluated_depsgraph_get()
 data={}
 for k,oo in objects.items():
  e=oo.evaluated_get(dg);mm=e.data;mm.calc_loop_triangles()
  coords=np.empty((len(mm.vertices),3),'f');tri=np.empty((len(mm.loop_triangles),3),'i')
  mm.vertices.foreach_get('co',coords.ravel());mm.loop_triangles.foreach_get('vertices',tri.ravel())
  w=np.array(e.matrix_world);data[k]=(coords@w[:3,:3].T+w[:3,3],tri)
 h=validate.contacts(data,{'Metal','Pin','Seat'})
 if frame==1:
  scale=[1000.,-1000.,1000.]
  out['projection_check']=pin10.measure(data['Metal'][0]*scale,tags,data['Pin'][0]*scale)
 out['test_frames'][str(frame)]={'pairs':h['checked'],'hits':h['hits'],'raw':h['raw_overlap']}
 if h['hits'] or frame%25==0:print(frame,h['hits'],h['examples'],flush=True)
out['summary']={'mesh_count':len(data),'number_tested':len(out['test_frames']),'hits_f':[a for a,k in out['test_frames'].items() if k['hits']],'raw_f':[a for a,k in out['test_frames'].items() if k['raw']]}
print(out['projection'],out['projection_check'],out['summary'])
(R/'Audit/pin10.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
