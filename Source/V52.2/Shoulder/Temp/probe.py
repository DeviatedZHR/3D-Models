import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import *
def rigid(source,goal):
 a=source-source.mean(0);b=goal-goal.mean(0);u,s,v=np.linalg.svd(a.T@b)
 assert np.linalg.det(u@v)>0
 return a@u@v+goal.mean(0)

for name,ps in list(params.items())[1:]:
 q=make(*ps);t,h=build(q)
 print(name)
 for i,j,delta in [(0,938,[.3,-.9,0]),(954,939,[-.8,0,.6]),(958,937,[-.5,-.2,-.8])]:
  x=P[i];y=1000*q[i].astype(float)
  rot=rigid(x,y)
  print('pair',i,j)
  for dist in ([.1,.15,.2,.25,.3,.35,.4,.45] if i==0 else [.0,.15,.25,.5,.8,1,1.25,1.5,1.75,2.,2.25,2.5]):
   q[i]=((rot+dist*np.array(delta))*.001).astype('f')
   t[i]=tree(i,q)
   count={k:len(hits(i,k,t,q))for k in [0,937,938,939,940,943,954,958,974]}
   if i==954 and dist==.25:q954=q[i].copy()
   print(dist,{k:v for k,v in count.items()if v})
  if i==954:q[i]=q954;t[i]=tree(i,q)

