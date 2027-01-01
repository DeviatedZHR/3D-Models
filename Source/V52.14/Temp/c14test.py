import sys,os
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'))
sys.dont_write_bytecode=True
from core14 import *
s=source()['U1'];activate(s,0);ob=ids(s)

import body14,coat14,hits14 as h
from sleeve12 import points,mesh
body14.apply(s,ob,'A3')
report=coat14.apply(s,ob)
print([(k,len(x['u1_slots']),x['patch_tris'],x['transition_triangles'])for k,x in report.items()],flush=True)
data={}
for i in [0,1,13,25,37,85,120,130,140,150,160,171]:
 activate(s,i)
 trees={}
 def geo(k):
  if k not in trees:
   m=mesh(ob[k]);m.calc_loop_triangles()
   p=points(m)*.001
   t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
   trees[k]=(p,t,h.BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True))
  return trees[k]
 res={}
 for name,pair in h.parts.items():
  x,y=pair.split('/')
  if not set((x,y)).intersection(['0938','0939','0941','0942']):continue
  n=h.hits(*geo(x),*geo(y),x==y)
  if n:res[name]=n
 print(i,res,flush=True)
 for k in ['0938','0939','0941','0942','0972','0940']:
  p,t,_=geo(k)
  data[k+'v'+str(i)]=p*1000.;data[k+'f'+str(i)]=t
 
 if i in [0,1,25,37,85,120,130,171]:
  for x,y in [('0938','0972'),('0938','0938'),('0938','0940'),('0938','0943'),('0939','0972'),('0939','0939'),('0939','0940'),('0939','0936')]:
   p,a,X=geo(x);q,b,Y=geo(y);j=np.array(X.overlap(Y),'i').reshape(-1,2)
   if x==y:j=j[j[:,0]<j[:,1]]
   if not len(j):continue
   j=j[np.linalg.norm(p[a[j[:,0]]][:,:,None]-q[b[j[:,1]]][:,None,:],axis=3).min((1,2))>.000002]
   if len(j):
    print("pairs",a[j[:1,0]],b[j[:1,1]],flush=True)
    pp=coat14.coords(ob[x].data.vertices)
    ids0=np.unique(a[j[:,0]])
    u,x0,y0,_=coat14.chart(pp[ids0],1 if x=='0938'else -1)
    print(i,x,y,'uvl',np.r_[u.min(),u.max(),x0.min(),x0.max(),y0.min(),y0.max()].round(1),'ids',ids0[:12],flush=True)

np.savez('Temp/c14preview.npz',**data)
Path('Temp/c14sample.json').write_text(json.dumps(report))

