import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
sc,t,oo=start();modify(sc,oo,False)
o=oo['0940'];track(o)
mm=k.v[k.lab=='0940'];pts=np.unique([i for f,h in json.load(open(A6/'co.json')) for p in h for i in p])
vg=group(o,'536 test',pts)
m=o.modifiers.new('adjust','SMOOTH');m.vertex_group=vg.name
def zone(T):
 x,y,z=mm[T].mean(1).T
 return np.select((z<1150,(abs(x)<91)&(y<-95),(y<-71)&(z>1280),y<-24,(x<0),(x>=0)),[0,1,2,3,4,5])
for f in [0,171,25,37,70,85,130,136,140,150,160,163]:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 skin=tree(*geom(oo['0972'],dg));dress=tree(*geom(oo['Dress'],dg));ms=[]
 for it,amount in [(1,0),(1,.063),(1,.12),(1,.2),(1,.35),(1,.5),(2,.44),(3,.45),(4,.47)]:
  m.iterations=it;m.factor=amount;C.view_layer.update()
  p,T,mp=indexed(o,C.evaluated_depsgraph_get());g=tree(p,T);h=selfcheck(g,T)
  zs=zone(np.c_[T[h[:,0]],T[h[:,1]]])
  ms.append(''.join(hex(min(15,len(zs[zs==n])))[2:]for n in range(6))+('*' if len(hits(skin,g))+len(hits(dress,g))else ''))
 print(f,*ms,flush=True)
