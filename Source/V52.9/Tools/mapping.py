"""Raw vertex and triangle correspondence and evaluated pose snapshots. No motion cache reuse."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from start529 import *
from assembly import ids,rigof,coords
d=ROOT/'Mapping';out=ROOT/'Blender/V52.9-基石少女.blend'
load(out);ss={s['trial']:s for s in B.scenes}
base=ss['C3+D3']
allids=sorted(ids(base))
def digest(a):return hashlib.sha256(a.tobytes()).hexdigest()
def rigdef(sc):
 r=rigof(sc)
 return [(b.name,b.parent.name if b.parent else '',np.array(b.matrix_local).reshape(-1).tolist())for b in r.data.bones]
def fingerprint(sc,export=False):
 records={};m=ids(sc)
 for n in sorted(m):
  o=m[n];t=o.data;t.calc_loop_triangles()
  tri=np.empty((len(t.loop_triangles),3),'i');t.loop_triangles.foreach_get('vertices',tri.ravel())
  p=coords(t.vertices);uv=np.empty((len(t.loops)if t.uv_layers else 0,2),'f')
  if t.uv_layers:t.uv_layers.active.data.foreach_get('uv',uv.ravel())
  w=np.asarray([(pt.index,g.group,g.weight)for pt in t.vertices for g in pt.groups],'f')
  loops=np.empty(len(t.loops),'i');t.loops.foreach_get('vertex_index',loops)
  poly=np.empty(len(t.polygons),'i');t.polygons.foreach_get('loop_start',poly)
  if export:data[n+'_loops']=loops;data[n+'_poly']=poly
  elif digest(tri)!=head[n]['tri']:data[sc['trial']+'_'+n+'_tri']=tri
  records[n]=dict(orig_faces=digest(loops)+digest(poly),points=len(p),polys=len(t.polygons),tri=digest(tri),xyz=digest(p),uv=digest(uv),weights=digest(w),groups=[g.name for g in o.vertex_groups],material=[a.name if a else None for a in t.materials])
  if export:
   for tag,a in [('co',p),('tri',tri),('uv',uv),('weights',w)]:data[n+'_'+tag]=a
   for ix in t.attributes:
    if ix.name.startswith('S529_'):
     a=np.empty(len(ix.data),'i' if ix.data_type=='INT' else 'f');ix.data.foreach_get('value',a);data[n+'_'+ix.name]=a
 return records
data={};rig=rigdef(base)
head=fingerprint(base,True)
report=dict(sha256=sha(out),source_sha256=sha(dst),scenes=list(ss),rig=rig,base=head,edits={},seams={'0943':['0937','0938','0939','0940'],'0974':['0937','0938','0939','0940']},invalidate=['V49-V52.8 motion-space corrections','cloth collision contacts, proxy and pressure','sleeve/ornament anchors','web and game runtime deformation exports','XPBD, collider and seam cache'],status=dict(M='Blender candidate only',C='110 discrete poses per case, selected pairs only',R='not exported, no release'))
full={};sample={};stats={}
for k,sc in ss.items():
 C.window.scene=sc;sc.frame_set(0);C.view_layer.update();v8.inspect_links(sc)
 cur=fingerprint(sc);assert rigdef(sc)==rig
 assert sorted(cur)==allids
 mod=report['edits'][k]={}
 for n in allids:
  changed=[j for j in head[n]if cur[n][j]!=head[n][j]]
  assert set(changed)<=set(['xyz','tri']),(n,changed)
  if changed:
   p=coords(ids(sc)[n].data.vertices);data[k+'_'+n+'_delta']=p-data[n+'_co']
   mod[n]=[changed,float(np.linalg.norm(data[k+'_'+n+'_delta'],axis=1).max()*1000)]
 full[k]=[]
 stats[k]={}
 for f in [*range(1,110),0]:
  sc.frame_set(f);C.view_layer.update()
  r=rigof(sc)
  bones=[[np.round(np.array(r.pose.bones[b].head)*1000,3).tolist() for b in chain]for chain in [
    ['DEF-Spine','DEF-RibCage','DEF-Chest','DEF-Neck','DEF-Head'],
    *[['DEF-'+a+'.'+s for a in ['Shoulder','UpperArm_1','Forearm_1','Wrist','Finger_Middle2']]for s in 'RL'],
    *[['DEF-'+a+'.'+s for a in ['Thigh_1','Knee_1','Foot','Toes']]for s in 'RL']]]
  full[k].append(bones)
  if f not in [0,1,13,25,37,85,97,109]:continue
  mm=read_meshes(sc);t={n:(p*.001,i) for n,(p,i)in mm.items()}
  stats[k][f]=dict(contact=v8.contacts(t,{'Metal','Pin','Seat'})['hits'],joints=links.joints(sc))
  for n,(p,i) in mm.items():
   if n in ['0972','Dress','0937','0940','0943','0974','0938','0939','0538','0954','0958','0000','Metal','Seat','Pin','0948','0949','0950','0941','0942']:
    sample[k+'_'+str(f)+'_'+n]=p.astype('f')
 print('MAP',k,len(mod),stats[k][37],flush=True)
restore=original();orig=fingerprint(restore);assert rigdef(restore)==rig
assert allids==sorted(orig)
report['source_mesh_difference']={i:[n for n in head[i]if head[i][n]!=orig[i][n]]for i in allids if head[i]!=orig[i]}
assert all(set(a)<=set(['xyz','tri']) for a in report['source_mesh_difference'].values())
report['blender_to_runtime']='identity vertex order to AR2. Original integer vertex groups maintained. New post-skin nodes, pose action and shape keys require evaluation or reimplementation for game / web. XYZ m rest, XYZ mm evaluated.'
np.savez_compressed(d/'Rest.npz',**data);np.savez_compressed(d/'Evaluated.npz',**sample)
dump(d/'handoff.json',report);dump(ROOT/'Audit'/'full_check.json',stats)
(ROOT/'Audit'/'bones.json').write_text(json.dumps(full,separators=(',',':')))
print('VERIFIED',len(rig),len(allids),report['source_mesh_difference'])
