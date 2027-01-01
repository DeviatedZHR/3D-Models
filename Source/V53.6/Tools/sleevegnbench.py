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
ns=['0937','0938','0939']
for n in ns:
 o=obs[n]; print(n,len(o.data.vertices),len(o.data.polygons),[(m.name,m.show_viewport)for m in o.modifiers])
 if o.data.shape_keys:print([a.name for a in o.data.shape_keys.key_blocks][:15])
def get(n):
 o=obs[n];m=o.evaluated_get(dg).data;p=coords(o,dg)
 t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return p,t

fr=[0,13,24,30,37,48,117,130,138,140,150,160,163,171]
def quick(label):
 dd={};dc={}
 for f in fr:
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  def get(n):
   o=obs[n];m=o.evaluated_get(dg).data;p=coords(o,dg)
   t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
   return p,t
  p,t=get('0972');u=tree(p,t)
  for n in ns:
   p,t=get(n);pair=selfcheck(tree(p,t),t)
   a,b=t[pair[:,0]],t[pair[:,1]]
   e=np.linalg.norm(p[a[:,:,None]]-p[b[:,None,:]],axis=-1).min((1,2))>.0005
   h=u.overlap(tree(p,t))
   dd.setdefault(n,[]).append([len(e),int(e.sum()),len(h)])
   if len(h):
    ii=t[np.array(h)[:,1]];dc.setdefault(n,set()).update(np.unique(ii))
 print(label,'avg',np.round(np.mean([dd[n]for n in ns],1),2).tolist(),'max',np.max([dd[n]for n in ns],1).tolist(),'hits',[(n,len(e))for n,e in dc.items()],flush=True)

import sleevegn as sl
blocks={n:sl.configure(n,obs[n])for n in ns}
for n in ns:sl.weld(obs[n])
for margin,scale,mix in [(6,1.15,1),(7,1.25,.88),(8,1.3,1),(10,1.2,1),(6,1.8,1),(7,1.4,.97)]:
 for n in ns:
  a,b,c=blocks[n];a.default_value=margin*.001;b.default_value=scale;c.default_value=mix
 quick((margin,scale,mix))
