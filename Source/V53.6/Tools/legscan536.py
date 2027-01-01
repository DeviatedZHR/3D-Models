import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
sc,t,oo=start();modify(sc,oo,True)
for f in [0,16,37,85,130,140,147,148,149,150,151,155,159,160,161,171]:
 activate(sc,f);dg=C.evaluated_depsgraph_get();g=tree(*geom(oo['0972'],dg));logs=[]
 for n in 'Dress 0940 0937 0938 0939 0943 0959 0960 0973 0965 0966'.split():
  p,t=geom(oo[n],dg);h=hits(g,tree(p,t))
  if len(h):
   idx=np.unique(t[h[:,1]]);print('skin',n,f,len(h),p[idx].mean(0).round())
  if n in ['0965','0966']:
   u=tree(*geom(oo['0959' if n=='0965' else '0960'],dg))
   logs.append([n,len(hits(u,tree(p,t))),round(min(u.find_nearest(a)[3]for a in p),1),round(min(g.find_nearest(a)[3]for a in p),1)])
 print(f,logs if f in [0,150,160]else '',flush=True)
