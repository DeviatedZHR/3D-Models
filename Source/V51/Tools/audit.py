"""No production cache reads. Verify identity correspondence and do a sparse unchanged-rig motion screen."""
import numpy as np,os,json,gzip,hashlib,sys,struct
from pathlib import Path
from scipy.spatial.transform import Rotation
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
D=Path(__file__).resolve().parents[1]; A=D/'Audit';R=D.parent/'V49'
def w(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def dig(p):
 with p.open('rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
sh=np.load(A/'shapes.npz')
an=np.load(R/'Physics/Anatomy/body.npz')
web=gzip.decompress((R/'Model/Web/anatomy.gz').read_bytes())
n,t=struct.unpack_from('<2I',web,24)
assert (n,t)==(18319,36634)
ptr=32
for name,kind,num in [('pos','<f4',3*n),('faces','<u4',3*t),('ids','u1',4*n),('weights','<f4',4*n)]:
 v=np.frombuffer(web,kind,num,ptr);ptr+=v.nbytes
 ok=np.array_equal(v,an[name].ravel())
 print('Web/Anatomy',name,ok,flush=True)
 if name=='pos':assert ok
assert np.array_equal(an['pos'],sh['O'])
b0=np.array([x['pivot']for x in read(R/'Rig/rig156.json')])
J=an['ids'];W=an['weights'];F=an['faces']
assert len(b0)==156 and W.shape==(n,4)
fng={}
for role in ['master','game']:
 rec=read(R/'Edits/V51'/('inspect-02-'+role+'.json'))
 assert not rec['skeleton_changed'] and not rec['missing_action_owners'] and not rec['changed_packed_images']
 assert list(rec['changed_objects'].values())==[['shapes']]
 assert rec['candidate']==dig(D/'Blender'/(role+'.blend'))
 fng[role]=rec
 w(A/('inspect-'+role+'.json'),rec)
import open3d as o3
def mesh(p,f):
 return o3.geometry.TriangleMesh(o3.utility.Vector3dVector(np.asarray(p,float)),o3.utility.Vector3iVector(np.asarray(f,np.int32)))
out={}
for k in 'OABC':
 p=sh[k];res={}
 for typ in ['game','master','web']:
  f=F if typ=='web' else np.load(A/(typ+'-rest.npz'))['tri']
  m=mesh(p,f)
  e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True)
  count=connected_components(coo_matrix((np.ones(len(e[0])),e[0].T),shape=(n,n)).tocsr(),directed=False,return_labels=False)
  res[typ]=dict(vertices=n,triangles=t,components=int(count),boundary_edges=int((e[1]==1).sum()),nonmanifold=int((e[1]>2).sum()),is_vertex_manifold=m.is_vertex_manifold(),orientable=m.is_orientable(),self_intersections=len(m.get_self_intersecting_triangles()))
 out[k]=res;print(k,res['game'],flush=True)
w(A/'static.json',out)
mr=D/'Mapping';mr.mkdir(exist_ok=True)
np.savez_compressed(mr/'body-index.npz',master_game_web=np.arange(n,dtype='i'),game_faces=np.load(A/'game-rest.npz')['tri'],web_faces=F,master_faces=np.load(A/'master-rest.npz')['tri'],region=an['region'])
# Each body export is a research input only, with old weights kept explicitly for a raw comparison.
for k in 'ABC':
 np.savez_compressed(mr/('body-'+k+'.npz'),pos=sh[k],faces=F,source_bone_ids=J,source_weights=W,guide_mm=sh['guide_'+k],delta=sh[k]-sh['O'])
w(mr/'handoff.json',dict(project='V51',status='STATIC STUDY ONLY / WAITING FOR SELECTION',baseline='V48',body='V49/0972',coat_comparison='V50.1-G1 display only',mapping='Body only. 1:1 master, game, KFB7 and physics control vertex order. Use role-specific triangle arrays.',edits='Three default-off body shapes. No rig, wardrobe, weights, topology, UV or motion edits.',sources=read(A/'source.json'),rig=dig(R/'Rig/rig156.json'),clips={p.name:dig(p) for p in (R/'Motion/Clips').glob('*.bin')},ui=read(A/'reopen.json'),exports={p.name:dig(p) for p in mr.glob('*.npz')},do_not_reuse=['V48 and V49 body, shorts, cloth displacement / normal tables, attachment and collision calibrations','V50 and V50.1 poses, seam/contact and garment corrections including 0943, 0974, 0975','Any old replay as a production master; old KFB7, GLB, Fit and frame streams as V51 output'],M='static body only; no design selection',C='not certified',R='not run; no switch'))
def raw(p,rec):
 r=Rotation.from_quat(rec[:,:4]).as_matrix()
 M=rec[:,4:]
 dst=np.zeros_like(p,dtype=float)
 for j in range(4):
  b=J[:,j]
  dst+=W[:,j,None]*(np.einsum('nab,nb->na',r[b],p-b0[b])+M[b])
 return dst
screen={}
for clip,frames in {'soft':[50],'guide':[7,38],'overhead':[26],'left':[63],'seat':[64,107,117],'rise':[13]}.items():
 stream=np.fromfile(R/'Motion/Clips'/(clip+'.bin'),'<f4').reshape(-1,156,7)
 for frame in frames:
  name=clip+'-%03d'%frame;screen[name]={}
  for k in 'OABC':
   p=raw(sh[k],stream[frame-1]);assert np.isfinite(p).all()
   screen[name][k]=len(mesh(p,F).get_self_intersecting_triangles())
  print(name,screen[name],flush=True)
w(A/'raw-screen.json',dict(method='V49 156-bone uncorrected LBS / KFB7 faces / intersecting nonadjacent triangle pairs. Diagnostic, not a clothing or contact test.',results=screen))
