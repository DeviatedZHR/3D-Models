"""Source integrity, skin palette checks, FK wrist and outsole tracking in Blender world axes."""
from pathlib import Path
import gzip, struct, json, hashlib
import numpy as np
from scipy.spatial.transform import Rotation
from retarget import ref,mat,F,source,mapping,Bvh
p=Path(__file__).resolve().parent
site=p.parent/'Site/assets'
read=lambda f:json.loads(f.read_bytes())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
rig=read(p/'rig156.json')
ns=[b['name']for b in rig]
pivot=np.array([b['pivot']for b in rig])
meta=read(site/'model.json')
assert rig==meta['rig']
raw=gzip.decompress((site/'character.glb.gz').read_bytes())
assert hashlib.sha256(raw).hexdigest()==meta['assetHash']
k=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+k])
acc=g['accessors'][g['meshes'][0]['primitives'][0]['attributes']['POSITION']]
base=28+k+acc.get('byteOffset',0)+g['bufferViews'][acc['bufferView']].get('byteOffset',0)
def sole(X,r,M,index):
 st,n=meta['objs']['Game_%04d'%index];o=base+st*36
 v=np.ndarray((n,3),'<f4',raw,o,(36,4))
 ids=np.ndarray((n,4),'u1',raw,o+24,(36,1))
 w=np.ndarray((n,4),'<u2',raw,o+28,(36,2))/65535
 assert np.all(w[:,0]==1) and np.all(ids[:,0]==ids[0,0])
 i=int(ids[0,0])
 return 1000*((v-pivot[i])@M[:,i].transpose(0,2,1)+X[:,i,None])
def stats(a):
 return dict(count=len(a),mean=float(np.mean(a)),p95=float(np.percentile(a,95)),peak=float(np.max(a)))if len(a)else dict(count=0)
def test(c,z):
 path=p/(c['id']+'.bin')
 assert path.stat().st_size==c['frames']*len(rig)*7*4
 A=np.fromfile(path,'<f4').reshape(c['frames'],len(rig),7).astype(float)
 assert np.isfinite(A).all()
 q=A[:,:,:4];X=A[:,:,4:]
 M=Rotation.from_quat(q.reshape(-1,4)).as_matrix().reshape(q.shape[:2]+(3,3))
 err=float(np.max(abs(np.linalg.norm(q,axis=2)-1)))
 assert err<.00001
 extra=[]
 for i,t in enumerate(ns):
  if t.startswith(('Sleeve_','Drape_','Hair_','Silk_')):
   j=rig[i]['parent'];guess=X[:,j]+(M[:,j]@(pivot[i]-pivot[j]))
   extra.append(float(np.max(np.linalg.norm(X[:,i]-guess,axis=1)))*1000)
   assert np.allclose(abs(np.sum(q[:,j]*q[:,i],axis=1)),1,atol=1e-6)
 info=dict(id=c['id'],split=c['split'],frames=len(A),stream_sha256=sha(path),quaternion_length_error=err,
           helpers=len(extra),helper_max_deviation_mm=max(extra),root_net_m=(X[-1,0]-X[0,0]).tolist(),root_distance_m=float(np.sum(np.linalg.norm(np.diff(X[:,0],axis=0),axis=1))))
 ctrl=np.load(p/'control'/(c['id']+'.npz'))
 # Estimate source-to-rig displacement agreement after scaling and removal of constant origins.
 src=Bvh(p/'sources'/z['source'])
 pos,spin,calib,metric=source(src,mapping(src),*z['inclusive'],24)
 A0=.5*(pos['hipL']+pos['hipR'])
 B0=.5*(X[:,ns.index('DEF-Thigh_1.L')]+X[:,ns.index('DEF-Thigh_1.R')])
 info['hip_displacement_error_mm']=stats(1000*np.linalg.norm((A0-A0[0])-(B0-B0[0]),axis=1))
 for ss,ind in [('L',962),('R',964)]:
  x=sole(X,q,M,ind)
  v=[]
  for f,(a,b) in enumerate(zip(x[:-1],x[1:])):
   planted=(np.abs(a[:,2])<=3)&(np.abs(b[:,2])<=3)
   if planted.sum()<3 or np.linalg.norm(np.ptp(a[planted,:2],axis=0))<90:continue
   d=np.median(np.linalg.norm((b-a)[planted,:2],axis=1))
   v.append([f,float(d)])
  w='IK-Wrist.'+ss
  target=ref(w)+(ctrl['pos'][:,ctrl['names'].tolist().index(w)]-np.array(F[w]['p']))@mat(w).T
  actual=X[:,ns.index('DEF-Wrist.'+ss)]
  wrist=np.linalg.norm(actual-target,axis=1)*1000
  info[ss]=dict(sole_min_mm=float(x[:,:,2].min()),sole_below_minus_1mm=int(np.sum(x[:,:,2].min(axis=1)<-1)),
                flat_step_xy_mm=stats([v0 for f,v0 in v]),flat_step_pairs=v,low_mm=x[:,:,2].min(axis=1).tolist(),
                wrist_pivot_to_ik_goal_mm=stats(wrist),wrist_bounds_m=[actual.min(0).tolist(),actual.max(0).tolist()])
 print(c['id'], 'hipPeak',round(info['hip_displacement_error_mm']['peak'],3),'root',round(info['root_distance_m'],3),
       [(i,round(info[i]['sole_min_mm'],3),info[i]['flat_step_xy_mm']['count'],round(info[i]['flat_step_xy_mm'].get('peak',-1),2),round(info[i]['wrist_pivot_to_ik_goal_mm']['peak'],3))for i in 'LR'])
 return info
lock=p/'split.lock.json'
assert sha(lock)=='b53b0343058a3272f2be37695042ad04ba2da7c2647901eb3ea1749b6d06158c'
records={r['id']:r for r in read(lock)}
for z in records.values():assert sha(p/'sources'/z['source'])==z['sha256']
report=dict(split_sha256=sha(lock),glb_sha256=meta['assetHash'],samples=[test(c,records[c['id']])for c in read(p/'clips.json')])
(p/'body_qa.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
