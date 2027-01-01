from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()/'Tools'))
from core15 import *
from sleeve12 import points,mesh,spin
from sleeve13 import coords
import hits13 as hit
from mathutils.bvhtree import BVHTree
sc=source()['A2'];ob=ids(sc)
ks=args[0]
if 'body' in args:
 import body15;body15.apply(sc,ob,ks)
if 'shoulder' in args:
 import shoulder15;shoulder15.apply(sc,ob,ks)
sys.path.insert(0,str(U));import s15ax2 as axilla15
print(axilla15.apply(sc,ob,ks),flush=True)
for f in ([171,172,173,174]+list(range(171)) if 'full' in args else [171,172,173,174,1,2,3,4,37,85,0,130,168,75,92,103]):
 activate(sc,f)
 v={};c={}
 keys=['0940','0938','0939','0972','Dress','0937']
 for n in keys:
  m=mesh(ob[n]);m.calc_loop_triangles();q=points(m);v[n]=q
  tri=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel());p=q*.001
  c[n]=(p,tri,BVHTree.FromPolygons(p.tolist(),tri.tolist(),all_triangles=True))
 if f in [171,172,173,174,1,2,3,37]:
  np.savez(U/f's15-{ks}-{f}.npz',**v,**{'f'+n:x[1]for n,x in c.items()})
 result={b:hit.hits(*c['0940'],*c[b],unique=b=='0940') for b in keys}
 result={n:j for n,j in result.items() if j}
 if 'full' not in args or result:print(f,result,flush=True)
 if f in [171,1,2,172,173,174]:
  for b,count in result.items():
   x,tf,t=c['0940'];y,g,w=c[b]
   js=np.array(t.overlap(w));js=js[js[:,0]<js[:,1]]if b=='0940' else js
   l=tf[js[:,0]];r=g[js[:,1]]
   keep=np.linalg.norm(x[l][:,:,None]-y[r][:,None,:],axis=-1).min((1,2))>2e-6
   print('hits',f,b,np.unique(l[keep]),np.unique(r[keep]),flush=True)
