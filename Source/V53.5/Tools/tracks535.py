from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from hit535 import *
for j in [171,37,130,160]:
 a=np.load(U/f'proto{j}.npz');p=a['p'];V=a['v'];g=tree(p,T)
 print('FRAME',j)
 for key in ['0937','0938','0939','0940','0943','0959','0960']:
  f=F[fl==key];t=tree(V,f);h=hits(t,g)
  if len(h):
   for r in (q[T[h[:,1]]].mean(1),v[f[h[:,0]]].mean(1),V[f[h[:,0]]].mean(1)):
    r[:,0]=abs(r[:,0]);print([*map(int,r.min(0)),*map(int,r.max(0))],end=' ')
   print(key,len(h))
  if key=='0940':
   hp=hits(t,tree(V,F[fl=='Dress']))
   if len(hp):
    pts=V[f[hp[:,0]]].mean(1);print('coat-dress',len(pts),pts.min(0).round(),pts.max(0).round())

