import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
sc,t,oo=start()
modify(sc,oo,True)

from hit535 import tree,hits
for fr in [0,171,25,37,115,118,120,130,160]:
 activate(sc,fr);dg=C.evaluated_depsgraph_get()
 for n,x in [('0954','0939'),('0958','0940')]:
  p,f=geom(oo[n],dg);v,u=geom(oo[x],dg);h=tree(v,u);m=hits(tree(p,f),h);pts=np.unique(f[m[:,0]])
  q=np.array([np.dot(np.array(ret[1]),pt-ret[0]) for pt in p for ret in [h.find_nearest(pt)]])
  print(fr,n,'hits',len(m),'q',np.round(np.percentile(q,[0,5,95,100]),2),'nearest',np.round([q[pts].min(),q[pts].max()],1) if len(pts) else [],'n',len((q<0).nonzero()[0]))
  if n=='0958':print(q[[11,12,16,23,34,35,49,275,279,280,281,282]].round(2))
  else:print(q[[176,178,179,180,181,182,183,184,188,189,190,191]].round(2))
