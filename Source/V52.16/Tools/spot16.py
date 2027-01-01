import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from core16 import *
import hits16 as hit
from sleeve12 import mesh,points
rr.load(D/args[0])
keep={'skin','skinInner','skinCoat','skinL','skinR','skinCollar','skinHook','hookArm','hookRibbon','armL','armR','coatSelf','collar','armcoatL','armcoatR','clipL','clipR','seal','seal2','seal3','seal4','stitchL','stitchR','panelL','panelR','coat','self','skinSelf','seamClip','badge','badgeSleeve','stitchSelf','metalSleeve'}
hit.parts={k:v for k,v in hit.parts.items()if k in keep}
hit.parts.update(metalCuff='0942/0956',neckHead='0010/Dress')
ref={tuple(k.split('_')):np.asarray(v,dtype=int).T for k,v in json.loads((D.parent/'V52.13/Mapping/seams13.json').read_bytes())['seams'].items()}
for k in args[1:]:
 sc=next(s for s in B.scenes if s['trial']==k)
 ob=ids(sc);out={};worst=0.
 for f in [0,1,13,14,25,33,37,49,61,85,105,120,121,130,145,150,160,171]:
  activate(sc,f)
  names=set('/'.join(hit.parts.values()).split('/'))
  v=[];g={};i=0;xyz={}
  for n in names:
   m=mesh(ob[n]);p=points(m);xyz[n]=p;v.append(p)
   m.calc_loop_triangles();ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
   g[n]=(slice(i,i+len(p)),ix,ix.tolist());i+=len(p)
  for (a,b),(x,y)in ref.items():worst=max(worst,float(np.linalg.norm(xyz[a][x]-xyz[b][y],axis=1).max()))
  for name,num in hit.sample(np.concatenate(v),g).items():
   if num:out.setdefault(name,[]).append([f,num])
 print(k,'gap',round(worst,5),'other',{n:t[:6]for n,t in out.items()if n not in ('metalSleeve','metalCuff')},'metal',{n:len(t)for n,t in out.items()if n in ('metalSleeve','metalCuff')},flush=True)

