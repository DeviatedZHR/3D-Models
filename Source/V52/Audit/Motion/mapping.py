"""V52 index-transfer evidence, not a new runtime asset or a simulation."""
import numpy as np,sys,hashlib,json,csv
from pathlib import Path
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from collections import Counter
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
root=out.parents[2];V=root/'V52';b=root/'V50.1';u=root/'V50'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,str(u/'Physics/engine'))
import skin
report=read(out/'results.json')
assert report['base_recomputed_match']
inputs={'E2':root/'V51.2/Temp/fit-E2.npz','V52':V/'Fit/fit-V52.npz'}
for k,p in inputs.items():assert sha(p)==report['inputs'][k]
mon=read(b/'Mapping/handoff.json')
for path in ('Blender/bridge.npz','Mapping/seams501.json','Mapping/profile.npz','Mapping/splits.csv'):assert sha(b/path)==mon['candidate_inputs'][path]
for path in ('Model/Web/garments50.json','Rig/cloth50.json','Model/Web/character-static.glb.gz'):assert sha(u/path)==mon['reference_pins'][path]
seam=read(b/'Mapping/seams501.json')
br=np.load(b/'Blender/bridge.npz')
cfg=read(u/'Rig/cloth50.json')
tri=np.load(root/'V51.1/Temp/tri.npz')
gar=read(u/'Model/Web/garments50.json')
lining=np.load(u/'Lining/lining.npz')
M={};T={};archive={};bases={k:dict(np.load(p)) for k,p in inputs.items()}
record=dict(inputs=report['inputs'],note='Index lookup for the 12 checked meshes only. No runtime asset, no cage transfer for new details, no rig or cache. Recompute support and contact before using.',panels={})
for k in (937,938,939,940,943,944,946,947,972,973,974,975):
 tag=f'Game_{k:04d}';q=tri[f'{k:04d}'];n=len(bases['E2'][tag])
 if k<972:t=skin.tris(k)
 elif k in (972,973):t=np.load(u/'Physics/Anatomy'/('body.npz' if k==972 else 'shorts.npz'))['faces']
 else:t=np.array(gar[k-974]['faces']).reshape(-1,3)
 if k==944:m=np.load(root/'V49/Rig/Blender/split.npz')[tag]
 elif k in (972,973):m=np.arange(n)
 else:m=br[f'map{k}']
 if str(k) in cfg['mapping']:assert np.array_equal(m,cfg['mapping'][str(k)])
 assert np.array_equal(np.unique(m),np.arange(n))
 T[k]=t;M[k]=m
 assert len(t)==len(q)
 table={tuple(sorted(face)):i for i,face in enumerate(q)}
 assert len(table)==len(q)
 ix=np.array([table[tuple(sorted(face))] for face in m[t]])
 assert np.array_equal(np.sort(ix),np.arange(len(q)))
 corners=np.argmax((m[t][:,:,None]==q[ix][:,None,:]),axis=2)
 assert np.array_equal(np.take_along_axis(q[ix],corners,axis=1),m[t])
 assert np.all((corners[:,1]-corners[:,0])%3==1)
 archive[f'vertex{k}']=m.astype('i')
 archive[f'face{k}']=ix.astype('i')
 archive[f'corners{k}']=corners.astype('u1')
 rec=record['panels'][str(k)]=dict(game_vertices=n,old_web_vertices=len(m),triangles=len(t),same_face_order=bool(np.array_equal(ix,np.arange(len(t)))),same_indices_and_corner_order=bool(np.array_equal(m[t],q)),changed_vs_E2=report['mesh_delta']['V52'].get(tag,{}))
 if k<972:rec['offset']=skin.sel(k).start
print('Reordered faces',[k for k,r in record['panels'].items()if not r['same_face_order']])
def loc(i):
 for key,(a,z) in cfg['ranges'].items():
  if a<=i<z:return int(key),int(M[int(key)][i-a])
 raise ValueError(i)
rows=[[*loc(a),*loc(z)]for a,z in seam['pairs']]
assert np.array_equal(br['joined'],rows)
assert len(seam['rows'])==203 and len(rows)==231
for k in [974,975]:
 anchors=[[i,*loc(j)]for i,j in seam['anchors'][str(k)]]
 assert np.array_equal(br['anchors'+str(k)],anchors)
for name in ('joined','anchors974','anchors975'):archive[name]=br[name]
record['seam_rows']=dict(Counter(r['piece']for r in seam['rows']))
record['seam_pairs']=dict(Counter(r[0] for r in rows))
splits=list(csv.DictReader(open(b/'Mapping/splits.csv',encoding='utf-8-sig')))
record['split_pairs']={}
for tag,sample in bases.items():
 q={i:sample[f'Game_{i:04d}'][m].astype(float)*1000 for i,m in M.items()}
 distances=np.array([np.linalg.norm(q[int(row['panel'])][int(row['i'])]-q[int(row['panel'])][int(row['j'])]) for row in splits])
 record['split_pairs'][tag]=dict(total=len(distances),max_mm=float(distances.max()),above_0p2mm=int(np.count_nonzero(distances>.2)))
 for k,w in [(937,24),(938,112),(939,112),(940,32)]:
  # Weld only for geodesic graph construction. Keep authored UV splits intact.
  xyz,inv=np.unique(q[k],axis=0,return_inverse=True);inv=inv.reshape(-1)
  faces=inv[T[k]]
  e=np.unique(np.sort(np.vstack([faces[:,[a,(a+1)%3]]for a in range(3)]),1),axis=0)
  length=np.linalg.norm(xyz[e[:,0]]-xyz[e[:,1]],axis=1)
  graph=csr_matrix((length,e.T),shape=(len(xyz),len(xyz)))
  targets=[r[0]for r in seam['pairs']]+[r[1]for r in seam['anchors']['974']]
  bounds=skin.sel(k);pins=np.unique([inv[x-bounds.start]for x in targets if bounds.start<=x<bounds.stop])
  dist=dijkstra(graph,directed=False,indices=pins,min_only=True)[inv]
  assert np.isfinite(dist).all()
  archive[f'{tag}_distance_mm{k}']=dist.astype('f')
  rec=record['panels'][str(k)]
  rec['guard_mm']=w;rec[tag+'_guard_vertices']=int((dist<=w).sum())
  if tag=='V52':
   mask=dist<=w
   archive[f'guard{k}']=mask
   rec['guard_changed']=int(np.sum(mask!=(archive[f'E2_distance_mm{k}']<=w)))
   rec['changed_inside_guard']=int(np.sum(mask & np.any(sample[f'Game_{k:04d}'][M[k]]!=bases['E2'][f'Game_{k:04d}'][M[k]],axis=1)))
pin975=lining['anchors']>=0
assert np.array_equal(np.flatnonzero(pin975),br['anchors975'][:,0])
assert np.allclose(lining['body_weight'][~pin975].sum(1),1.,atol=1e-5) and np.all(lining['body_weight'][pin975]==0)
edges,c=np.unique(np.sort(np.vstack([T[975][:,[i,(i+1)%3]]for i in range(3)]),1),axis=0,return_counts=True)
boundary=np.unique(edges[c==1])
archive['boundary975']=boundary
record['lining975']=dict(boundary=len(boundary),pinned=int(pin975.sum()),body_weight_rows=int((~pin975).sum()),retire_existing_weights=True)
print(record['seam_rows'],record['split_pairs'],record['lining975'])
np.savez_compressed(out/'mapping.npz',**archive)
record['mapping_sha256']=sha(out/'mapping.npz')
(out/'mapping.json').write_text(json.dumps(record,ensure_ascii=False,indent=1),'utf8')

