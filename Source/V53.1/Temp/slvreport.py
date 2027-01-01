"""Independent final-run F1 elongation, same-edge baseline and curvature checks."""
from pathlib import Path
import json,numpy as np,hashlib,sys
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R.parent/'V53/Tools'))
from flank53 import profile,select_reference
def rnd(x):
 return round(float(x),5)
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def measures(k):
 d=dict(np.load(T/f'{k}.npz'));tag=d['ids'][d['part']]
 q=np.load(T/f'natural{k}.npz')['v'][0]
 p=np.load(T/f'film{k}.npy',mmap_mode='r')
 assert np.max(abs(p[d['frames']]-d['v']))<.001
 out={}
 for n,side in [('0938','L'),('0939','R')]:
  ids=np.flatnonzero(tag==n)
  e=d['edge'][tag[d['edge'][:,0]]==n]-ids[0]
  f=d['f'][tag[d['f'][:,0]]==n]
  v=p[1:,ids].astype('d')
  l=np.linalg.norm(v[:,e[:,0]]-v[:,e[:,1]],axis=2)
  valid=l[0]>2;rat=l[:,valid]/l[0,valid]
  j,i=np.unravel_index(rat.argmax(),rat.shape)
  z=np.arange(1250,1094,-5)
  pr=profile(q[f],side,z)[:,1]
  m2=abs(np.diff(pr,n=2))
  rec=out[side]=dict(valid=int(valid.sum()),events=int((rat>2).sum()),peak=rnd(rat[j,i]),frame=int(j+1),edge=e[valid][i].tolist(),max_p95=rnd(np.percentile(rat,95,axis=1).max()),outer_mm=pr.tolist(),reverse_steps=int((np.diff(pr)<0).sum()),mean_abs_second_diff=rnd(m2.mean()),max_abs_second_diff=rnd(m2.max()))
  if side=='L':
   j=np.flatnonzero((np.sort(e,axis=1)==[945,1147]).all(1))[0]
   rec.update(tracked=dict(edge=[945,1147],F001_mm=rnd(l[0,j]),F137_mm=rnd(l[136,j]),ratio=rnd(l[136,j]/l[0,j]),peak=rnd(l[:,j].max()/l[0,j])))
  if k=='Q1':
   independent=np.load(T/('slv'+n+'.npz'))['p']
   rec['max_abs_change_from_independent_fit']=rnd(abs(independent-q[ids]).max())

  print(k,side,rec['peak'],rec['events'],rec['mean_abs_second_diff'],rec.get('tracked'))
 return out
r=dict(method='F001 through F170. All native sleeve edges whose own F001 length exceeds 2 mm. Each edge in each sample counted separately whenever elongation exceeds twice its own F001 length. Front outer sleeve silhouette sampled from F171 geometry of main sleeve only, at Z=1250 to 1095 every 5 mm downward, using the mean absolute second difference at interior samples. References use the dominant physical Cloth1 sleeve of each PMX, from the F001 equivalent standing pose. This reports changes of slope, not actual stress or physical curvature.',source_sha=hashfile(R/'Tools/sleeve531.py'),models={k:measures(k)for k in ['Q0','Q1']})
for k in ['D','X']:
 r['models'][k]={}
 for side in ['L','R']:
  pr=profile(select_reference(k,side),side,np.arange(1250,1094,-5))[:,1];m2=abs(np.diff(pr,n=2))
  r['models'][k][side]=dict(outer_mm=pr.tolist(),reverse_steps=int((np.diff(pr)<0).sum()),mean_abs_second_diff=rnd(m2.mean()),max_abs_second_diff=rnd(m2.max()))
(R/'Audit'/'slv531.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),'utf8')
