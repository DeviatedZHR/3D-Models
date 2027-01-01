from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core14 import *
sys.path.insert(0,str(Path.cwd()/'Temp'))
import s14s4 as s
import body14
from sleeve12 import points,mesh
import hits13 as hit
from mathutils.bvhtree import BVHTree
ks=args[0];allf=args[-1]=='full'
sc=source()['U1'];ob=ids(sc)
print(body14.apply(sc,ob,ks),flush=True)
print(s.apply(sc,ob,ks),flush=True)
groups={}
for i,j,ff in [('0939','0942','0936'),('0938','0941','0935')]:
 for a in [i,j,ff]:
  for b in ['0972',i,'0940','Dress','0937','0943','0974',ff]:groups[a+'/'+b]=[a,b]
for f in ([0,1,37,85,120,130,140,150,160,171,13,24,35,49,122,126,154] if not allf else [171]+list(range(171))):
 activate(sc,f)
 v={};c={}
 for n in {n for a,b in groups.values()for n in [a,b]}:
  m=mesh(ob[n]);m.calc_loop_triangles();q=points(m);v[n]=q
  tri=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel());p=q*.001
  c[n]=(p,tri,BVHTree.FromPolygons(p.tolist(),tri.tolist(),all_triangles=True))
  if f in [171,0,1,37,120]:
   pass
 if f in [171,0,1,37,120]:
  np.savez(U/f's14-4{ks}-{f}.npz',**v,**{'f'+n:x[1]for n,x in c.items()})
 result={key:hit.hits(*c[a],*c[b],unique=a==b) for key,(a,b) in groups.items()}
 result={n:j for n,j in result.items() if j}
 if not allf or result:print(f,result,flush=True)
 if f in [1,171]:
  for pairs,count in result.items():
   a,b=pairs.split('/')
   if b in ['0938','0939'] and a in ['0935','0936']:continue
   x,tf,t=c[a];y,g,w=c[b]
   js=np.array(t.overlap(w));js=js[js[:,0]<js[:,1]]if a==b else js
   l=tf[js[:,0]];r=g[js[:,1]]
   keep=np.linalg.norm(x[l][:,:,None]-y[r][:,None,:],axis=-1).min((1,2))>2e-6
   print('hits',f,pairs,((x[l[keep]]*1000).mean(1).min(0)).round(1),((x[l[keep]]*1000).mean(1).max(0)).round(1),l[keep][:3],r[keep][:3],flush=True)

