from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'Tools'),str(R/'FoldStudy/Tools'),str(R/'FoldStudy/Temp')]
from base5311 import *
FR=Path(__file__).resolve().parents[1]
import importlib
S=dict(np.load(FR/'Temp/rearrear1orig.npz'))
for item in sys.argv[sys.argv.index('--')+1:]:
 rl=importlib.import_module(item);D={}
 for n in ['Dress','0940','0972','0973','0610','0727','0611','0728','0953']:
  v=S[n+'v'].copy();t=S[n+'t']
  if n in rl.labels:v[:,1]+=rl.pull(v,n)*1000
  D[n]=(v,t,tree(v,t))
 print('test',item)
 for n,j in [('Dress','Dress'),('0940','0940'),('Dress','0940'),('Dress','0972'),('Dress','0973'),('0610','Dress'),('0727','Dress'),('0611','Dress'),('0728','Dress'),('0610','0972'),('0727','0972'),('0953','Dress')]:
  v,t,g=D[n];vv,tt,h=D[j]
  z=hits(g,h)if n!=j else selfcheck(g,t)
  if len(z):
   a=v[t[z[:,0]]].mean(1)
   print(n,j,len(z),a.min(0).round().astype(int).tolist(),a.max(0).round().astype(int).tolist())
   if True:print(sorted(set(t[z].ravel().tolist()))[:50]);print(a.round().astype(int).tolist()[:40])
 for n in ('Dress','0940'):
  for xx in [-76.3,76.3]:
   print(n,xx,[round(float(t[0].y),1) if t[0] else None for t in (D[n][2].ray_cast((xx,500,zz),(0,-1,0))for zz in [180,160,140,120,102,80,55,20,0,-20,-40,-60,-80,-100])])

