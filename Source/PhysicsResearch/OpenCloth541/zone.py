import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify as m
import numpy as np
m.init()
for i in [0,130,147,155,156,158,160,161,162,164]:
 v,f=m.raw('mid',i);z,g=m.raw('out',i)
 a=m.tree(v,f);b=m.tree(z,g);p=a.overlap(b)
 def near(x):
  pt,no,face,s=b.find_nearest(x);q=x-np.array(pt);return [s,q@np.array(no),*list(no),*q]
 if i==161:
  u=np.unique(f[[x for x,y in p]]);w=np.unique(g[[y for x,y in p]])
  print('mid index',len(u),u[:30],u[-10:],'out',w[:15])
  for fr in [0,155,158,161]:
   print(fr,'mid',m.raw('mid',fr)[0][u].min(0),m.raw('mid',fr)[0][u].max(0),'out',m.raw('out',fr)[0][w].mean(0))
  print('inter sample',v[u[:3]],np.array([near(x)for x in v[u[:3]]]).round(2))
 q=np.array([near(x)for x in v])
 print(i,len(p),'signed negative',sum(q[:,1]<-.01),'range',np.percentile(q[:,0],[0,2,50,98]).round(2),'minS',q[:,1].min().round(2),'dir',q[q[:,1].argmin(),2:5].round(2))
print('mid overall bounds',v.min(0),v.max(0))