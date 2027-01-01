"""Search the untested HOLD windows, using S1's body-heading convention and exact source cadence."""
from pathlib import Path
import sys,json,numpy as np,os
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base.parent/'V49/Motion'))
from bvh385 import Bvh
from scipy.ndimage import gaussian_filter1d
def windows(fn):
 used=[]
 for k in ['V55.6','V56','V56.1','V57']:
  for f in (base.parent/k/'Audit').glob('*.json'):
   if f.stat().st_size>200000:continue
   try:d=json.loads(f.read_bytes())
   except:continue
   if isinstance(d,dict) and 'source_range'in d and fn.name in str(d.get('source','')):used.append(d['source_range'])
 a=Bvh(fn)
 p=a.fk()[0][::5,:,[1,0,2]]*[1,-1,1]
 def angle(key):
  v=p[:,a.idx['Left'+key]]-p[:,a.idx['Right'+key]]
  return np.unwrap(np.arctan2(v[:,1],v[:,0]))
 phi=np.degrees(gaussian_filter1d(.6*angle("UpLeg")+.4*angle("Arm"),4.1))
 candidates=[]
 for n in [96,82,76,68]:
  for i in range(0,len(phi)-n,2):
   lo=i*5;hi=(i+n-1)*5
   if any(lo<=b and hi>=a for a,b in used):continue
   w=phi[i:i+n]
   candidates.append([round(np.ptp(w),1),lo,hi,round(w[-1]-w[0],1),round(max(abs(np.diff(w)))*24),round(sum(abs(np.diff(w))))])
 out=[]
 for e in sorted(candidates,key=lambda e:abs(e[3])+.40*e[4],reverse=True):
  if all(e[2]<q[1] or q[2]<e[1] for q in out):
   out.append(e);print(fn.name[:5],e,flush=True)
 return dict(used=used,picks=out,sha256=a.sha)
data={fn.name:windows(fn) for fn in sorted((base.parent/'V49/Motion/sources/hold').glob('*.bvh'))}
(base/'Audit/spin-scan.json').write_text(json.dumps(data,indent=2),'utf8')
