import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from core16 import *
import hits16 as hit
from sleeve12 import mesh,points
rr.load(D/args[0]);ks=args[1:]
hit.parts={k:v for k,v in hit.parts.items()if k in ['collar','skinCollar','seal2','seamClip','badge','clipL','clipR','collarMetal','collarSeat','skin','neckHead','neckHair']}
for k in ks:
 sc=next(s for s in B.scenes if s['trial']==k)
 ob=ids(sc);out={};worst=0.
 for f in [0,1,3,5,7,8,10,12,13,14,16,17,18,19,20,21,22,23,25,28,33,37,74,79,85,91,105,109,111,115,119,120,121,122,123,124,125,127,130,132,135,137,140,142,145,150,160,169,171]:
  activate(sc,f)
  names=set('/'.join(hit.parts.values()).split('/'))
  v=[];g={};i=0
  for n in names:
   m=mesh(ob[n]);p=points(m);v.append(p)
   m.calc_loop_triangles();ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
   g[n]=(slice(i,i+len(p)),ix,ix.tolist());i+=len(p)
  for name,num in hit.sample(np.concatenate(v),g).items():
   if num:out.setdefault(name,[]).append([f,num])
 print(k,'remaining',{n:t[:8]for n,t in out.items()},flush=True)

