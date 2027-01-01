import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
sc,t,oo=start();modify(sc,oo,False)
o=oo['0940'];track(o)
vg=o.vertex_groups['536 · 外衣折边'];m=o.modifiers[-1]
g=[[141,145,146,147,148,149,150,154],[307,311,353,2500,2501,2502,2503,2504,2505]]
values=[.18,.25,.34,.42,.48,.54,.61,.68,.75,.82,.92,1.]
d=np.zeros((len(values),3),int)
for f in [0,171,1,12,25,37,80,85,118,122,123,124,130,134,136,137,138,140,142,144,146,150,155,156,157,160,163]:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 skin=tree(*geom(oo['0972'],dg));dress=tree(*geom(oo['Dress'],dg));ls=[]
 for i,amount in enumerate(values):
  vg.add(g[0]+g[1],amount,'REPLACE')
  o.data.update();C.view_layer.update()
  p,T,mp=indexed(o,C.evaluated_depsgraph_get());b=tree(p,T);h=selfcheck(b,T)
  l=(p[T[h[:,0]],0].mean(1)<0).sum()
  d[i]+=(l,len(h)-l,len(hits(b,skin))+len(hits(b,dress)));ls.append(str(l)+str(len(h)-l))
 print(f,*ls,flush=True)
print('stats',d.tolist(),flush=True)
