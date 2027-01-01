import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
sc,t,oo=start()
modify(sc,oo,True)

import badge536
from hit535 import tree,hits
badge536.apply(oo)
print('ids',len(ids(sc)),len(oo))
for fr in [171,0,37,130]:
 for s in [sc,t]:
  activate(s,fr);dg=C.evaluated_depsgraph_get();ob=ids(s)
  for n,x in [('0000','0938'),('0954','0939'),('0958','0939'),('0974','0937')]:
   p,f=geom(ob[n],dg);v,u=geom(ob[x],dg);g=tree(v,u)
   vals=np.array([g.find_nearest(pt)[3]for pt in p]);print(fr,s['trial'],n,p.min(0).round().astype(int),p.max(0).round().astype(int),'nearest',np.percentile(vals,[0,50,100]).round(1),'hits',len(hits(g,tree(p,f))),flush=True)
from studio535 import engine,shot
engine()
shot(sc,U6/'badge171.webp',171,0,(0,0,1290),405,(797,555),4)
shot(sc,U6/'badge37.webp',37,0,(0,0,1350),630,(797,555),4)
