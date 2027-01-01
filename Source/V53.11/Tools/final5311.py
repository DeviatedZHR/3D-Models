import sys,numpy as np,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];A=R/'Audit';U=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.5/Tools'))
import kit535 as k
def read(f):return json.loads((A/(f+'.json')).read_text('utf8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
data=read('cutsInfo')
assert data['sha256']==sha(R/'Blender'/data['master'])
original=next((R.parent/'V53.10/Blender').glob('*贴合与全身形变.blend'))
assert sha(original)=='02aada0653bb2ff260087b8725a3b280ba97c57d30e3ab4a56a21b3f361baf55'
out=dict(master=data['sha256'],source=sha(original),trials={},motion='Project test set F000 to F171')
d=[np.load(U/('Y'+str(i)+'.npy'),mmap_mode='r') for i in range(4)]
i=k.lab=='Dress';t=k.F[i[k.F].all(1)];e=k.edges(t)
ref=np.load(R.parent/'V53.10/Temp/X1.npy',mmap_mode='r')
L=lambda x:np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1)
standing=L(d[0][0]);m=standing>1
for j,x in enumerate(d):
 tag='Y'+str(j)
 audit=read(tag)
 assert not audit['issues'] and not audit['stats']['head_diff'][0]
 if j<2:
  assert sha(U/(tag+'.npy'))==sha(U/'disk'/(tag+'.npy'))
  for ext in ['_bones.npz','_coat.npz']:
   a,b=[np.load(U/folder/(tag+ext))for folder in ['','disk']]
   assert all(np.array_equal(a[key],b[key]) for key in a.files)
 assert all(np.array_equal(v,w) for v,w in zip(x,d[1] if j>1 else ref)) if j==0 else True
 if j>1:assert all(np.array_equal(v[len(k.v):],w[len(k.v):])for v,w in zip(x,d[1]))
 if j==3:assert all(np.array_equal(v,w)for v,w in zip(x,d[2]))
 stretch=np.stack([L(v)/np.maximum(standing,.001)for v in x])
 r=stretch[160]
 q=np.flatnonzero(m&(r>2))
 if not j:baseline=q
 if j:assert np.array_equal(q,baseline),(j,q,baseline)
 item=dict(issues=len(audit['issues']),F160_edges_over2=e[q].tolist(),F160_edge_count=len(q),F160_peak=float(r[m].max()),count=int(m.sum()),F160_p995=float(np.percentile(r[m],99.5)),F160_side_before_indices=[77918,77921,77924],F160_side_ratios=[float(r[np.flatnonzero((e==[a,b]).all(1))[0]])for a,b in [(77918,77936),(77921,77941),(77924,77927)]],all_frames_over_2=(stretch[:,m]>2).sum(1).tolist(),frames=int(len(x)),F160_white_dress_near_seat=int(np.sum(np.abs(x[160,:len(i)][i,2]-515)<5)),F160_white_dress_min_z=float(np.min(x[160,:len(i)][i,2])))
 out['trials'][tag]=item;print(tag,item['F160_edge_count'],item['F160_side_ratios'],item['F160_white_dress_near_seat'],item['F160_white_dress_min_z'],flush=True)
z=read('shoulderVisibilityFull')
assert len(z['poses'])==172 and len(z['angles'])==120
r=np.array([v['rows']for v in z['poses'].values()])
out['visible_views']=(r>0).sum((0,1)).tolist()
out['visible_samples']=r.sum((0,1)).tolist()
assert r[:,:,1].sum()==0 and not any(read('shoulderTest')['totals'])
(A/'final5311.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
print('OK')
