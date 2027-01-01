"""Measure the finished meshes in world space against U1, post skinning and modifiers.
Sampled vertices for amplitudes. All triangles for wing pair contact counts.
"""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
wings='0612 0635 0658 0681 0704 0729 0752 0775 0798 0821'.split()
cloth=['0940','Dress','Cascade','Turn','Middle']
ribs=['0948','0949','0950']
hair=['0538','0539','Locks']
ids=wings+cloth+ribs+hair
obs={k:get(k) if k!='Locks' else next(o for o in s.objects if o.name.startswith('K2 / F1.SideLocks')) for k in ids}
tri={};idx={};rest={};seq={k:[] for k in ids};pairs={};limit={}
for k,o in obs.items():
 ob=evaluate(o);m=ob.data;n=len(m.vertices)
 if k in wings+cloth:
  t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel());tri[k]=t.tolist()
 ix=np.unique(np.linspace(0,n-1,min(720,n),dtype=int))
 if k in ribs:
  assert len(o.data.vertices)==n
  zz=np.array([v.co.z for v in o.data.vertices])
  bound=(1.257,1.261,1.197)[ribs.index(k)]
  ix=np.arange(n,dtype=int);limit[k]=zz>bound+.0001
 idx[k]=ix
trim=[f'{j:04d}' for j in range(1,9)]
sockets={};attachments={}
if mode=='read':
 for k in wings:
  m=obj(k).modifiers[-1]
  pieces=[f'{int(k)+j:04d}' for j in (1,2,21,22)]
  assert all(obj(u).modifiers[-1].node_group==m.node_group and np.allclose(obj(u).matrix_world,obj(k).matrix_world,atol=1.e-6)for u in pieces)
  attachments[k]=pieces
for f in range(first,first+528):
 sample(f)
 tree={}
 for k in ids:
  ob=evaluate(obs[k]);m=ob.data;W=np.asarray(ob.matrix_world)
  v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
  if k in tri:
   pp=v@W[:3,:3].T+W[:3,3];tree[k]=BVHTree.FromPolygons(pp.tolist(),tri[k],all_triangles=True)
  seq[k].append((v[idx[k]]@W[:3,:3].T+W[:3,3]).astype('f'))
 pairs[str(f)]={a+'/'+b:count for a in wings for b in wings+cloth if (b in cloth or a<b) and (count:=len(tree[a].overlap(tree[b])))}
 if mode=='read':
  for k in trim:
   ob=evaluate(obj(k));v,t=surface(k);W=np.array(ob.matrix_world);v=v@W[:3,:3].T+W[:3,3]
   hit=bvh(v,t).overlap(tree['0940'])
   if hit:sockets.setdefault(str(f),{})[k]=len(hit)
 if not (f-first)%48:print('sampled',f,flush=True)
sha=hashlib.sha256(path.read_bytes()).hexdigest()
cache=base/'Temp'/'world60.npz';p0=base/'Audit'/'contacts-U1.json'
if mode=='base':
 np.savez(cache,**seq)
 p0.write_text(json.dumps(dict(sha=sha,pairs=pairs),indent=1),'utf8')
else:
 prev=json.loads(p0.read_bytes());assert prev['sha']==hashlib.sha256((root/'V59/Blender/基石少女-V59-U1.blend').read_bytes()).hexdigest()
 hits={f:dict(U1=prev['pairs'][f],V60=pairs[f])for f in pairs if prev['pairs'][f]!=pairs[f]}
 result=dict(source=sha,previous=prev['sha'],frames=528,wing_pairs=95,contact_count_changes=hits,displacements={},by_frame={},edging=attachments,rear_arc_hits=sockets)
 with np.load(cache)as q:
  for k in ids:
   d=(np.asarray(seq[k],'d')-q[k])*1000
   a=np.linalg.norm(d,axis=2)
   v=np.linalg.norm(np.diff(d,axis=0),axis=2)
   acc=np.linalg.norm(np.diff(d,axis=0,n=2),axis=2)
   stats=dict(vertices=a.shape[1],maximum_mm=float(a.max()),peak=int(first+a.max(1).argmax()),mean_tip_mm=float(a.max(1).mean()),largest_step_mm=float(v.max()),largest_second_diff_mm=float(acc.max()))
   if k in limit:stats['ribbon_mount_max_mm']=float(a[:,limit[k]].max())
   result['displacements'][k]=stats
   result['by_frame'][k]=a.max(1).round(5).tolist()
   print(k,stats,flush=True)
 (base/'Audit'/('dynamics-'+tag+'.json')).write_text(json.dumps(result,indent=1),'utf8')
 print('wing differences',len(hits),flush=True)
