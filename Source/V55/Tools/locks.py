from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
import numpy as np
o=obj('0538');m=o.data
nei=[set() for _ in m.vertices]
for e in m.edges:
 a,b=e.vertices;nei[a].add(b);nei[b].add(a)
todo=set(range(len(nei)));comps=[]
while todo:
 stack=[todo.pop()];vs=set(stack)
 while stack:
  for v in nei[stack.pop()]:
   if v not in vs:stack.append(v);vs.add(v);todo.discard(v)
 comps.append(sorted(vs))
ev=evaluate(o);print('count',len(comps),len(m.vertices),len(ev.data.vertices))
if len(m.vertices)==len(ev.data.vertices):
 p=np.array([ev.matrix_world@v.co for v in ev.data.vertices])*1e3
 q=np.array([o.matrix_world@v.co for v in m.vertices])*1e3
 for i,vs in enumerate(comps):
  c=p[vs];a=c.min(axis=0);b=c.max(axis=0);v=np.argmin(c[:,2])
  if a[1]<-50 and a[0]<10 and a[2]<1540:
   print(i,len(c),np.rint(a).astype(int),np.rint(b).astype(int),'tip',np.rint(c[v]).astype(int),'rest',np.rint(q[vs[v]]).astype(int))
np.savez(base/'Temp/locks.npz',comps=np.array(comps,dtype=object),p=p,q=q)
