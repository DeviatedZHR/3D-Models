from pathlib import Path
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core15 import *
from sleeve12 import points,mesh
import hits14 as hh,shoulder15,body15
s=source()['A2'];activate(s,0);ob=ids(s)
k='B3'
print('body',body15.apply(s,ob,k),flush=True)
print('shoulder',shoulder15.apply(s,ob,k),flush=True)
labels=set(shoulder15.parts)
l=[]
for name,pair in hh.parts.items():
 x,y=pair.split('/')
 if not labels.intersection([x,y]) or name=='metalSleeve':continue
 if set([x,y]).intersection(['Cascade','Turn','Middle','0935','0936','0941','0942','0955','0956']):continue
 l.append((name,x,y))
for i in [0,1,8,13,18,25,37,44,60,70,80,85,92,98,103,107,114,120,130,140,145,150,155,160,165,170,171]:
 activate(s,i)
 trees={}
 def geo(k):
  if k not in trees:
   m=mesh(ob[k]);m.calc_loop_triangles()
   p=points(m)
   t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
   trees[k]=(p,t,hh.BVHTree.FromPolygons((p*.001).tolist(),t.tolist(),all_triangles=True))
  return trees[k]
 res={}
 for name,x,y in l:
  p,a,X=geo(x);q,b,Y=geo(y)
  j=np.array(X.overlap(Y),'i').reshape(-1,2)
  if x==y:j=j[j[:,0]<j[:,1]]
  if not len(j):continue
  j=j[np.linalg.norm(p[a[j[:,0]]][:,:,None]-q[b[j[:,1]]][:,None,:],axis=3).min((1,2))>.002]
  if not len(j):continue
  u=shoulder15.coords(ob[x].data.vertices)[np.unique(a[j[:,0]])]
  if i in (0,1,8,13,25,140):print(name,a[j[:2,0]],b[j[:2,1]],flush=True)
  res[name]=[len(j),u.min(0).round(1).tolist(),u.max(0).round(1).tolist()]
 if i in (0,1,171):np.savez('Temp/c15'+str(i)+'.npz',**{n:geo(n)[0]for n in labels})
 if res or i%10==0:print(i,res,flush=True)

