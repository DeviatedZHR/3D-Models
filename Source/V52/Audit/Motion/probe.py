"""Background Blender. Read-only V50.1 mesh topology and weights. No contact corrections or cache data."""
from pathlib import Path
import sys, json, hashlib, time, csv
import bpy
import numpy as np
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
start=time.monotonic()
out=Path(__file__).resolve().parent
D=out.parents[1];root=D.parent; R=root/'V49';prev=root/'V51'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
def v3(p):return [round(float(i)*1000,3)for i in p]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
source=root/'V50.1/Blender/game.blend'
raw=read(prev/'Mapping/handoff.json')
assert sha(source)==raw['sources']['g1']['sha256']
assert sha(R/'Rig/rig156.json')==raw['rig']
rig=read(R/'Rig/rig156.json')
assert len(rig)==156
names=[b['name'] for b in rig]
pivots=np.array([b['pivot'] for b in rig],float)
an=np.load(R/'Physics/Anatomy/body.npz')
kbody=972
pieces=[937,938,939,940,943,944,946,947,973,974,975]
between=[(975,940),(946,940),(975,946),(973,946),(973,975),(975,938),(975,939),(975,943),(946,938),(946,939),(944,946),(944,940),(944,975),(944,973),(940,973)]
# Contacts at seams and trims can be intended. Do not sum these pairs into body contacts.
frames={'soft':[50],'guide':[7,38],'overhead':[26],'left':[63],'seat':[64,107,117],'rise':[13]}
if '--quick' in args:frames={}

variants={'E2':root/'V51.2/Temp/fit-E2.npz'}
ref52=read(root/'V51.2/Mapping/handoff.json')
assert sha(variants['E2'])==ref52['files']['Temp/fit-E2.npz']
if '--base' not in args:variants['V52']=D/'Fit/fit-V52.npz'
ints=read(root/'工程管理/interfaces.json')
br=np.load(root/'V50.1/Blender/bridge.npz')
assert sha(root/'V50.1/Blender/bridge.npz')==ref52['upstream']['V50.1/Blender/bridge.npz']
assert ints['rig']['joints']==156 and ints['motion']['fps']==24 and ints['motion']['bytes_per_frame']==4368
assert ints['base_pins']['Rig/rig156.json']==raw['rig']
streams=ints['motion']['clips']
assert len(streams)==21 and sum(x['frames'] for x in streams)==2611
for clip in streams:
 c=clip['id']; path=R/clip['path']
 assert path.stat().st_size==4368*clip['frames'] and sha(path)==clip['sha256']==raw['clips'][c+'.bin'] and clip['fps']==24
label='first' if '--first' in args else 'quick' if '--quick' in args else 'base' if '--base' in args else 'results'
report={'source':raw['sources']['g1'],'rig_sha256':raw['rig'],'motion_sha256':{c:raw['clips'][c+'.bin'] for c in frames},'inputs':{k:sha(p) for k,p in variants.items()},'method':'Rest and uncorrected V49 raw LBS. V50.1 game triangles and weights. BVH overlap pairs against 0972. Side diagnostics at crossed cloth faces for static only. No contact solver, no per-frame corrections, no cloth simulation.','mesh':{},'samples':{},'static':{}}
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
old=np.load(prev/'Temp/fit-O.npz')
F={};J={};W={};flists={};P={};order=[kbody]+pieces
for k in order:
 n='Game_%04d'%k
 o=s.objects[n];m=o.evaluated_get(dg).data
 m.calc_loop_triangles()
 f=F[k]=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 flists[k]=f.tolist()
 v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 assert v.shape==old[n].shape and np.max(abs(v-old[n]))<1e-6
 ids=[names.index(g.name) for g in o.vertex_groups]
 j=J[k]=np.zeros((len(v),4),'i');w=W[k]=np.zeros((len(v),4),'f')
 for i,vert in enumerate(o.data.vertices):
  for l,g in enumerate(vert.groups):w[i,l]=g.weight;j[i,l]=ids[g.group]
 assert np.max(np.abs(w.sum(1)-1.))<1e-5 and w.min()>=0
 if k==972:
  ww=np.zeros((len(v),len(rig)));ref=np.zeros_like(ww)
  for l in range(4):
   ww[np.arange(len(v)),j[:,l]]+=w[:,l]
   ref[np.arange(len(v)),an['ids'][:,l]]+=an['weights'][:,l]
  assert np.max(np.abs(ww-ref))<1e-6
 report['mesh'][n]=dict(vertices=len(v),tris=len(f),faces_sha256=hashlib.sha256(f.tobytes()).hexdigest())
report.update(scope='128 original objects by index. Posing uses 11 body-contact panels only. No V52 trim meshes, no runtime or retargeting.',version='V52',all_21_original_tracks_verified=True,blender=bpy.app.version_string,bridge=sha(root/'V50.1/Blender/bridge.npz'),fps=24,frame_base=1,mesh_delta={})
with np.load(root/'V51.1/Temp/tri.npz') as reftri:
 for k in F: assert np.array_equal(reftri[f'{k:04d}'],F[k])
with np.load(variants['E2']) as ar:control=dict(ar)
assert len(control)==128
for tag,path in variants.items():
 with np.load(path) as d:
  assert set(d.files)==set(control)
  moved=report['mesh_delta'][tag]={}
  for key,x in control.items():
   y=d[key]
   assert x.shape==y.shape and np.isfinite(y).all()
   if not np.array_equal(x,y):
    ds=np.linalg.norm(y.astype(float)-x,axis=1)*1000
    moved[key]=dict(n=int(np.count_nonzero(ds)),max_mm=round(float(ds.max()),5))
  assert 'Game_0972' not in moved
  P[tag]={k:d[f'Game_{k:04d}'].astype(float) for k in order}
  assert all(len(v)==len(W[k]) and np.isfinite(v).all() for k,v in P[tag].items())
 assert sha(path)==report['inputs'][tag]

def pose_matrices(clip,index):
 rec=np.fromfile(R/'Motion/Clips'/(clip+'.bin'),'<f4').reshape(-1,156,7)[index-1].astype(float)
 q=rec[:,:4]
 assert np.max(abs(np.linalg.norm(q,axis=1)-1))<1e-4
 x,y,z,t=(q/np.linalg.norm(q,axis=1)[:,None]).T
 rot=np.array([[1-2*(y*y+z*z),2*(x*y-z*t),2*(x*z+y*t)],[2*(x*y+z*t),1-2*(x*x+z*z),2*(y*z-x*t)],[2*(x*z-y*t),2*(y*z+x*t),1-2*(x*x+y*y)]]).transpose(2,0,1)
 assert np.allclose(rot[3],np.array(Quaternion(rec[3,[3,0,1,2]]).normalized().to_matrix()),atol=1e-6)
 delta=rec[:,4:]-np.einsum('bij,bj->bi',rot,pivots)
 return rot,delta
def pose(tag,mats):
 if mats is None:return P[tag]
 r,t=mats
 ans={}
 for k,p in P[tag].items():
  v=np.zeros_like(p)
  for i in range(4):
   ids=J[k][:,i]
   v+=W[k][:,i,None]*(np.einsum('nij,nj->ni',r[ids],p)+t[ids])
  ans[k]=v
 return ans
def tree(p,k):return BVHTree.FromPolygons(p[k].tolist(),flists[k],all_triangles=True,epsilon=0.0)
def static_site(indices,k,p,b):
 if not len(indices):return None
 tt=F[k][indices];vs=np.unique(tt)
 hit=p[k][vs]
 worst=(0,None)
 for vert,x in zip(vs,hit):
  point,no,idx,dist=b.find_nearest(x.tolist())
  sign=float((x-np.array(point))@np.array(no))
  if sign<worst[0]:worst=(sign,int(vert))
 return {'cloth_face_n':len(indices),'bbox_mm':[v3(hit.min(0)),v3(hit.max(0))],'approx_inside_mm':round(-worst[0]*1000,3),'worst_v':worst[1],'worst_mm':None if worst[1] is None else v3(p[k][worst[1]])}
def cloth_clearance(q,b):
 # Estimate static garment vertex clearance to body triangles. A nearest-face
 # normal can be ambiguous at corners. Verify suspected interior points with
 # rays in three directions and the outward normals of the first hits.
 distance=np.empty(len(q))
 inside=[]
 for i,x in enumerate(q):
  pt,no,idx,dist=b.find_nearest(x.tolist())
  distance[i]=dist
  if (x-np.array(pt))@np.array(no)<0 and dist>1e-6:
   score=0
   for axis in ((1,.17,-.21),(-.33,1,.18),(.13,.23,1)):
    _,vec,hit,_=b.ray_cast(x.tolist(),axis)
    score+=int(hit is not None and np.array(vec)@axis>0)
   if score>=2:
    distance[i]*=-1;inside.append(i)
 worst=int(distance.argmin())
 return {'min_mm':round(float(distance[worst])*1000,4),'worst_v':worst,'worst_mm':v3(q[worst]),'p05_mm':round(float(np.percentile(distance,5))*1000,4),'inside_ids':inside}
def layer_sites(i,j,pair,p,base):
 q=np.asarray(pair,int).reshape(-1,2)
 delta=np.asarray([a.tolist() for a in q if base is not None and tuple(a) not in base],int).reshape(-1,2)
 def packs(pairs):
  if not len(pairs):return None
  a,c=pairs.T
  xmin=np.maximum(p[i][F[i][a]].min(axis=1),p[j][F[j][c]].min(axis=1))
  xmax=np.minimum(p[i][F[i][a]].max(axis=1),p[j][F[j][c]].max(axis=1))
  ctr=(xmin+xmax)/2
  return {'pair_count':len(a),'bbox_mm':[v3(ctr.min(0)),v3(ctr.max(0))],'tri_pairs':pairs.tolist(),'sample_centers_mm':[v3(x) for x in ctr[:12]]}
 return {'all':packs(q),'new_vs_E2':packs(delta) if base is not None else None}
rows=[];oldB={};old_layers={}
def seam_gap(p):
 result={}
 for key in ['joined','anchors974','anchors975']:
  runs=br[key]
  if key=='joined':gap=np.array([np.linalg.norm(p[i][j]-p[k][v]) for i,j,k,v in runs])
  else:gap=np.array([np.linalg.norm(p[int(key[-3:])][j]-p[k][v]) for j,k,v in runs])
  result[key]=dict(size=len(gap),max_mm=round(float(gap.max()*1000),6),above_0p1mm=int((gap>.0001).sum()),worst=runs[gap.argmax()].tolist())
 return result
report['layer_static']={};report['clearance_static']={}
report['self_static']={}
old_self={}
def self_sites(k,p,tree,tag):
 # Remove duplicate face pairs, shared local indices and UV-split geometric
 # neighbours, using a 2 micrometre threshold in the evaluated input space.
 q=np.array([(a,b) for a,b in tree.overlap(tree) if a<b],int).reshape(-1,2)
 if not len(q):return None
 a,b=q.T
 v=p[k][F[k]]
 dv=v[a,:,None,:]-v[b,None,:,:]
 q=q[np.min(np.sum(dv*dv,axis=3),axis=(1,2))>4e-12]
 if tag=='E2':old_self[k]=set(map(tuple,q))
 return layer_sites(k,k,q,p,old_self.get(k,set()) if tag=='V52' else None) if len(q) else None
def sample(n,mats):
 frame=report['samples'][n]={}
 for tag in variants:
  p=pose(tag,mats)
  b=tree(p,kbody);trees={k:tree(p,k)for k in pieces}
  counts={};regions={};nface={};new={};sites={};layers={}
  for k in pieces:
   pairs=np.asarray(b.overlap(trees[k]),int).reshape(-1,2)
   bodyidx,clothidx=pairs.T;clothidx=np.unique(clothidx)
   counts[k]=len(pairs);nface[k]=len(clothidx)
   reg=an['region'][F[972][bodyidx]].astype(int)
   reg=np.where(reg[:,1]==reg[:,2],reg[:,1],reg[:,0])
   regs,nums=np.unique(reg,return_counts=True)
   regions[k]={int(r):int(z)for r,z in zip(regs,nums)}
   if tag=='E2':oldB[(n,k)]=clothidx
   if tag=='V52':new[k]=np.setdiff1d(clothidx,oldB[(n,k)])
   if mats is None:
    sites[k]={'all':static_site(clothidx,k,p,b),'ids':clothidx.tolist()}
    if k in new:sites[k].update(new=static_site(new[k],k,p,b),new_ids=new[k].tolist())
  if mats is None:
   report['layer_static'][tag]={}
   report['clearance_static'][tag]={k:cloth_clearance(p[k],b) for k in pieces}
   report['self_static'][tag]={k:self_sites(k,p,trees[k],tag) for k in pieces}
  for i,j in between:
   nm=f'{i:04d}-{j:04d}'
   pp=trees[i].overlap(trees[j]);layers[nm]=len(pp)
   if mats is None:
    if tag=='E2':old_layers[nm]=set(pp)
    if pp:report['layer_static'][tag][nm]=layer_sites(i,j,pp,p,old_layers.get(nm))
  add={k:len(x)for k,x in new.items()}
  frame[tag]={'body_pairs':counts,'pair_count':sum(counts.values()),'cloth_face_count':sum(nface.values()),'cloth_faces':nface,'region_by_body':regions,'new_faces_vs_E2':add,'layer_pairs':layers}
  frame[tag]['raw_seams']=seam_gap(p)
  if mats is None:report['static'][tag]=sites
  if tag=='V52':
   prior=frame['E2']
   changed=set(report['mesh_delta'][tag])
   for i in pieces:
    if f'Game_{i:04d}' not in changed:assert counts[i]==prior['body_pairs'][i]
   for i,j in between:
    if not {f'Game_{i:04d}',f'Game_{j:04d}'}.intersection(changed):
     nm=f'{i:04d}-{j:04d}';assert prior['layer_pairs'][nm]==layers[nm]
  rows.append([tag,n,sum(counts.values()),sum(nface.values()),sum(add.values()) if add else '',*counts.values(),*layers.values()])
 print(n,' | '.join(f"{k} {v['pair_count']}/{v['cloth_face_count']}" for k,v in frame.items()),flush=True)
sample('rest',None)
for clip,nos in frames.items():
 for n in nos:sample(f'{clip}-{n:03d}',pose_matrices(clip,n))
for tag,path in variants.items():assert sha(path)==report['inputs'][tag]
if label=='results':
 base=read(out/'base.json')
 assert base['inputs']['E2']==report['inputs']['E2']
 for f,rows0 in base['samples'].items():
  assert json.loads(json.dumps(report['samples'][f]['E2']))==rows0['E2']
 report['base_recomputed_match']=True
report['elapsed_s']=round(time.monotonic()-start,2)
with (out/(label+'.csv')).open('w',newline='',encoding='utf-8-sig') as file:
 x=csv.writer(file)
 x.writerow(['version','pose','body_pairs','cloth_faces','new_faces_vs_E2',*[f'0972-{i:04d}' for i in pieces],*[f'{i:04d}-{j:04d}' for i,j in between]])
 x.writerows(rows)
save(out/(label+'.json'),report)
print('Completed',label,report['elapsed_s'])
