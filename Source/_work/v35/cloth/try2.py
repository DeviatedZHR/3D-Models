from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent))
from trial import *
C=f['肩颈 · 挂领内侧']
print("skin",C.min(0),C.max(0))
def test(par):
 Y=shape(X,par);A=audit(Y,F)
 for (i,j),t in A.items():
  if i==j:continue
  a=Y[i][F[i][t[:,0]]].mean(1);print(i,j,len(t),np.round([a.min(0),a.max(0)]).astype(int).tolist())
 for i,U in enumerate(Y):
  r=tree(U,F[i])
  for name,b in skin:
   t=r.overlap(b)
   if len(t)>0:
    a=Y[i][F[i][np.array(t)[:,0]]].mean(1);print(i,name,len(t),np.round([a.min(0),a.max(0)]).astype(int).tolist())
for par in [[13,9,5,1.6,0,2.6,0,3.9,7,4,3,2,1],[13,10,5,1.6,0,3,0,3.9,7,4,3,3,2],[13,10,5,1.6,0,2.5,0,4,7,2,3,5,1.1],[13,10,5,1.6,0,2.5,0,4,7,4.5,3,-2,1.1]]:
 print(par);test(par)
