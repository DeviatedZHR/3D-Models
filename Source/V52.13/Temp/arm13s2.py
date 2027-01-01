import sys
sys.path.insert(0,'Tools');sys.path.insert(0,'Temp')
from core13 import *
import sleeve12 as sl
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='U1')
activate(sc,0);ob=ids(sc);arm=rigof(sc)
for i in [26,155,35]:
 activate(sc,i)
 for n,idx,k,idsx in ([('0938',[94,96,95],'0940',[2423,2420,2418]),('0939',[812,806,811],'0940',[50,48,49])] if i==35 else [('0939',[452,1090,1112],'0939',[422,415,704])]):
  o=ob[n];p=sl.points(sl.mesh(o));q=sl.points(sl.mesh(ob[k]));m=o.data
  a,b,c=q[idsx]
  nr=sl.normalize(np.cross(a-b,c-b))
  print(i,n,idx,'dist',(p[idx]-a)@nr,'nr',nr,'pin',[m.attributes['pin50_2'].data[v].value for v in idx])
  print('local',np.linalg.inv(sl.spin(arm,o)[idx])@nr)
  print([(k.name,round(k.value,3)) for k in m.shape_keys.key_blocks if k.value>.05])
  for x in idx:
   print(x,sl.points(m)[x],np.flatnonzero(sl.lengths(sl.points(m)-sl.points(m)[x])<.02))

