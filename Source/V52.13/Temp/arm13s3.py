import sys
sys.path.insert(0,'Tools');sys.path.insert(0,'Temp')
from core13 import *
import sleeve12 as sl
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='U1')
activate(sc,0);ob=ids(sc);arm=rigof(sc)
for i in [35]:
 activate(sc,i)
 for n,idx in [('0940',[2423,2420,2418,50,48,49]),('0939',[422,415,704,1112,811,812])]:
  o=ob[n];p=sl.points(sl.mesh(o));m=o.data
  print(n,idx,'pin',[m.attributes['pin50_2'].data[v].value for v in idx] if 'pin50_2'in m.attributes else list(m.attributes.keys()))
  print('local',np.linalg.inv(sl.spin(arm,o)[idx])@np.array([-.90,-.094,.41]))
  print([(k.name,round(k.value,3)) for k in m.shape_keys.key_blocks if k.value>.05])
  for x in idx:
   print(x,sl.points(m)[x],np.flatnonzero(sl.lengths(sl.points(m)-sl.points(m)[x])<.02),np.flatnonzero(sl.lengths(sl.points(sl.mesh(ob['0940']))-p[x])<.1))
   if x==1112:print([list(f.vertices) for f in m.polygons if any(a==1112 for a in f.vertices)])
  for x in idx:
   v=sl.points(sl.mesh(ob['0943']))-p[x]
   print(x,'0943',np.argmin(sl.lengths(v)),sl.lengths(v).min(),v[np.argmin(sl.lengths(v))])
  print([(mm.name,mm.type) for mm in o.modifiers])
