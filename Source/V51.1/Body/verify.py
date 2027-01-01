"""Versioned identity map and diagnostic screens for D in the shared neutral coordinates."""
import os, sys
sys.dont_write_bytecode=True
for env in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
 os.environ[env]='1'
from build_d import root,out,save,read,digest
import numpy as np,gzip,struct
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from scipy.spatial.transform import Rotation
import open3d as o3
src=root/'V51/Audit';base=root/'V49'
source=read(root/'V51/Mapping/handoff.json')
an=np.load(base/'Physics/Anatomy/body.npz')
p=np.load(out/'D.npy',allow_pickle=False)
assert p.shape==(18319,3) and p.dtype==np.float32 and read(out/'dimensions.json')['D_sha256']==digest(out/'D.npy')
s=np.load(src/'shapes.npz')
assert np.array_equal(an['pos'],s['O'])
web=gzip.decompress((base/'Model/Web/anatomy.gz').read_bytes())
n,t=struct.unpack_from('<2I',web,24)
assert web[:4]==b'KFB7' and (n,t)==(18319,36634)
ptr=32
for name,kind,num in [('pos','<f4',3*n),('faces','<u4',3*t),('ids','u1',4*n),('weights','<f4',4*n)]:
 v=np.frombuffer(web,kind,num,ptr);ptr+=v.nbytes
 assert np.array_equal(v,an[name].ravel()),name
faces={'web':an['faces']};reg=an['region']
for typ in ['master','game','g1']:
 table=np.load(src/(typ+'-rest.npz'))
 assert np.array_equal(table['q'],s['O']) and np.array_equal(table['r'],reg)
 assert table['tri'].shape==(t,3)
 assert digest(root/source['sources'][typ]['path'])==source['sources'][typ]['sha256']
 faces[typ]=table['tri']
assert np.array_equal(faces['g1'],faces['game']) and np.array_equal(faces['game'],faces['web'])
J=an['ids'];W=an['weights'];F=faces['web']
b0=np.array([b['pivot']for b in read(base/'Rig/rig156.json')])
assert len(b0)==156 and J.shape==W.shape==(n,4)
assert np.max(abs(W.sum(1)-1))<1e-5
assert digest(base/'Rig/rig156.json')==source['rig']
clips={q.name:digest(q) for q in (base/'Motion/Clips').glob('*.bin')}
assert clips==source['clips']
np.savez_compressed(out/'body-index.npz',master_game_web=np.arange(n,dtype='i'),game_faces=faces['game'],web_faces=F,master_faces=faces['master'],region=reg)
np.savez_compressed(out/'body-D.npz',pos=p,faces=F,source_bone_ids=J,source_weights=W,guide_mm=s['guide_B'],delta=p-s['O'],delta_from_B=p-s['B'])
index=np.load(out/'body-index.npz')
ref=np.load(root/'V51/Mapping/body-index.npz')
assert all(np.array_equal(index[name],ref[name])for name in ref.files)
check=np.load(out/'body-D.npz')
assert np.array_equal(check['pos'],p)
assert np.max(np.abs(check['delta']+s['O']-p))<1e-6
save('handoff.json',dict(project='V51.1 D',status='STATIC FIT STUDY ONLY',baseline='V48',origin=source['sources'],input_shapes=digest(src/'shapes.npz'),source_B=digest(root/'V51/Mapping/body-B.npz'),rig156=source['rig'],clips=clips,body='0972',map='Identity in original model vertex order, 18319 rows. Use face indices by role. Game, G1, KFB7 and physics agree. Master has its own triangulation.',units='positions and deltas in metres, guide_mm in millimetres. D guide is B mapped targets. Rig and weights untouched.',exports={f:digest(out/f)for f in ('D.npy','body-D.npz','body-index.npz')},invalidate=source['do_not_reuse']+['V51 form and fit previews, all old collision, mapping outputs and simulated states must not stand in for V51.1 results.'],M='Static research mesh only',C='Not certified; unchanged-rig LBS screen only',R='Not run.'))
print('Mappings verified',flush=True)
def mesh(q,f):
 return o3.geometry.TriangleMesh(o3.utility.Vector3dVector(np.asarray(q,float)),o3.utility.Vector3iVector(np.asarray(f,np.int32)))
checks={}
for typ in ['master','game','web']:
 f=faces[typ];m=mesh(p,f)
 e,N=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True)
 count=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(n,n)).tocsr(),directed=False,return_labels=False)
 record=dict(vertices=n,triangles=t,components=int(count),boundary_edges=int((N==1).sum()),nonmanifold=int((N>2).sum()),is_vertex_manifold=m.is_vertex_manifold(),orientable=m.is_orientable(),self_intersections=len(m.get_self_intersecting_triangles()))
 print(typ,record,flush=True)
 assert record==read(src/'static.json')['B'][typ]
 checks[typ]=record
save('static.json',{'D':checks})

def raw(q,rec):
 r=Rotation.from_quat(rec[:,:4]).as_matrix()
 M=rec[:,4:]
 dst=np.zeros_like(q,dtype=float)
 for j in range(4):
  b=J[:,j]
  dst+=W[:,j,None]*(np.einsum('nab,nb->na',r[b],q-b0[b])+M[b])
 return dst
old=read(src/'raw-screen.json')
screen={};delta={};changed=np.any(p!=s['B'],axis=1)
for name,values in old['results'].items():
 clip,fr=name.split('-')
 stream=np.fromfile(base/'Motion/Clips'/(clip+'.bin'),'<f4').reshape(-1,156,7)
 record=stream[int(fr)-1]
 pairs={}
 for k,q in {'B':s['B'],'D':p}.items():
  pos=raw(q,record)
  assert np.isfinite(pos).all()
  hits=np.asarray(mesh(pos,F).get_self_intersecting_triangles())
  pairs[k]=set(map(tuple,np.sort(hits,axis=1).tolist()))
 assert len(pairs['B'])==values['B']
 screen[name]={k:len(v)for k,v in pairs.items()}
 removed=pairs['B']-pairs['D'];added=pairs['D']-pairs['B']
 assert all(changed[F[list(pair)]].any()for pair in (removed|added))
 def regions(pairs):
  d={}
  for pair in pairs:
   line='-'.join(map(str,sorted(np.unique(reg[F[list(pair)]]).tolist())))
   d[line]=d.get(line,0)+1
  return d
 delta[name]={'added':len(added),'removed':len(removed),'added_regions':regions(added),'removed_regions':regions(removed)}
 print(name,screen[name],delta[name],flush=True)
 save('raw-screen.json',dict(method=old['method'],B_recomputed_and_verified=True,screen_complete=len(screen)==len(old['results']),results=screen,pair_changes=delta))
