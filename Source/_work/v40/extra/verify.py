"""Run in this folder. Check all portable motion arrays and reproduce the table statistics."""
import hashlib,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
def load(file):return json.loads((p/file).read_text('utf8'))
src=p/'../../v385/data/hold/shuffle_turn_in_place.bvh'
assert hashlib.sha256(src.read_bytes()).hexdigest()==load('shuffle40.json')['sha256']
for name,n,t0 in [('hold',97,701),('left',82,701),('sit',54,911)]:
 v=np.load(p/(name+'.npz'))
 assert v['fps']==24 and (v['times']==np.arange(t0,t0+n)).all() and len(np.unique(v['names']))==len(v['names'])
 assert v['mat'].shape==(n,len(v['names']),4,4) and np.isfinite(v['mat']).all()
 print(name,v['mat'].shape,'OK')
for k in ('hold','left'):
 d=load(k+'_shoes.json')
 for t in ('before','after'):
  print(k,t,[(round(x['min_mm'],3),x['negative_0p1'],x['planted'],round(x['mean_xy_mm'],3))for x in d[t]])
for k in ('hold','fresh'):
 d=load('contact_'+k+'.json')['rows']
 for key in ('body','hand_pan','cuff_pan','sleeve_pan','liner','wrist_hardware'):
  v=np.array([r['cuts'].get(key,0) for r in d]);print(k,key,np.count_nonzero(v),np.median(v))
for label,rows in [('old',load('../../v396/palm/seat32.json')['after']),('new',load('score_J.json'))]:
 assert not any(r['mutual']for r in rows)
 for h in 'LR':
  G=np.array([r[h]['gap']for r in rows[-10:]])[:,:,0]
  palm=np.minimum(G[:,0],G[:,1]);tips=G[:,3:].min(1)
  hits=np.array([r[h]['hits']for r in rows])
  print(label,h,'palm tips count',np.median(G[:,1]),np.median(tips),np.sum((palm<5)&(tips<5)),'body cloth impacts',np.sum(hits[:,:2].any(1)),np.sum(hits[:,2:].any(1)))
  assert not hits[-10:].any()
if (p/'wrist.npz').exists():
 from scipy.spatial.transform import Rotation
 for k,v in np.load(p/'wrist.npz').items():
  for h,R in zip('LR',v.transpose(1,0,2,3)):
   print(k,h,'wrist peak',np.degrees(Rotation.from_matrix(R[1:]@R[:-1].transpose(0,2,1)).magnitude()).max())

