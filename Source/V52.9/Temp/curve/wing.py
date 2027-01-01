from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from test import *
import pose529,sleeve529
load();sc=setup('AR2')
c.apply(sc,3)
sleeve529.setup(sc)
o=next(o for o in sc.objects if o.type=='MESH' and test.getid(o)=='0937')
raw=c.xyz(o)
for frame in [0,1,13,25,37,85]:
 pose529.apply_pose(sc,frame)
 m=test.meshdata(sc)
 cv={}
 for n in ['Dress','0940','0937','Metal']:
  p,f=m[n];p=p*[1000,-1000,1000];cv[n]=p[f]
  if n=='0937'and frame==37:
   ids=np.unique(f[[1481,1486,1496]])
   print('changed',np.c_[ids,p[ids],raw[ids]].round(2))
 worst=(-999,None)
 for x in np.arange(-64,-48,.35):
  a={k:cut(v,0,x)for k,v in cv.items()}
  for z in np.arange(1317,1336,.4):
   s={n:depths(q,2,z)for n,q in a.items()}
   if not s['0937'] or not s['Metal']:continue
   delta=max(s['0937'])-min(s['Metal'])
   if delta>worst[0]:worst=delta,[x,z,s]
 print(frame,worst,flush=True)
