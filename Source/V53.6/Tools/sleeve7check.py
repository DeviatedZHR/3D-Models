from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
home=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(home/'Tools'),str(home.parent/'V53.5/Tools')]
from build535 import *
from hit535 import tree,selfcheck
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
from base536 import start,modify
sc,t1,obs=start();modify(sc,obs,extra=False)
ns=['0937','0938','0939','0943']

import sleeve536b as sl
sl.apply(obs)
fr=list(range(172))
def run():
 dd={};dc={};stats={}
 for f in fr:
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  def get(n):
   o=obs[n];m=o.evaluated_get(dg).data;p=coords(o,dg)
   t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
   return p,t
  p,t=get('0972');u=tree(p,t)
  for n in ns:
   p,t=get(n);g=tree(p,t);pair=selfcheck(g,t)
   h=u.overlap(g)
   dd.setdefault(n,[]).append([len(pair),len(h),len(p)])
   if len(h):
    ii=t[np.array(h)[:,1]];dc.setdefault(n,set()).update(np.unique(ii));print(f,n,'hit',np.round(p[ii].mean((0,1)),1),flush=True)
 for n in ns:
  a=np.array(dd[n]);print(n,'avg',np.round(a.mean(0),2),'max',np.max(a,0),'min',np.min(a,0),'hits',[(n,len(e))for n,e in dc.items()],flush=True)
  stats[n]={'samples':dd[n],'mean':a.mean(0).tolist(),'max':a.max(0).tolist(),'peak_frame':int(a[:,0].argmax())}
 (home/'Audit/sleeve536b.json').write_text(json.dumps(stats),'utf8')
run()
