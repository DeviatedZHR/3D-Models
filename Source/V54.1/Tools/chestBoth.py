from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import chestFit
T=ROOT541/'Temp'
tag=sys.argv[-1];s,o=load541('B1',next((T/'rev6').glob('*.blend')))
if tag=='latest':s,o=load541('B1',out)
elif tag!='old':chestFit.apply(s,o,tag)
import fitNeck
fitNeck.apply(s,o)
for fr in [171,37,130,126,134,150,160,*range(172)]:
 s.frame_set(fr);dg=C.evaluated_depsgraph_get();p,f=b16.geom(o['0940'],dg);tr=b16.tree(p,f)
 idx=np.load(ROOT541/'Tools/chestFit.npz')['inc']
 if fr==171:np.savez(T/(tag+'pos.npz'),p=p,f=f)
 a,b=b16.geom(o['0937'],dg);lap=b16.tree(a,b)
 for id in ['0972','Dress','Facing','0940']:
  hit=b16.hits(lap,b16.tree(*b16.geom(o[id],dg)))
  if len(hit):print(fr,'lapel',id,len(hit),flush=True)
 if len(b16.selfcheck(lap,b)):print(fr,'lapel self',len(b16.selfcheck(lap,b)),flush=True)
 z=np.array(b16.selfcheck(tr,f),int).reshape(-1,2)
 if len(z):
  l,h=f[z[:,0]],f[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
 if len(z):print(fr,'self',len(z),f[z[:3]].tolist(),flush=True)
 for key in ['0972','Dress','0937','Facing','0938','0939','0943']:
  v,t=b16.geom(o[key],dg)
  z=np.array(b16.hits(tr,b16.tree(v,t)),int).reshape(-1,2)
  if len(z) and key in ['0938','0939','0943']:z=z[np.isin(f[z[:,0]],idx).any(1)]
  if len(z):print(fr,key,len(z),f[z[:2,0]].tolist(),flush=True)
print('done')
