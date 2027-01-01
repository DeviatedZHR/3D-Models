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

fr=[0,117,120,121,123,126,129,130,135,137,138,142,144,148,150,157,158,159,160,162,163,164,171]

import sleeve536b as sl
sl.adjust_seam(obs)
blocks={n:sl.configure(n,obs[n])for n in ns}
for n in ns:
 sl.shape(n,obs[n]);a,b,c=blocks[n];a.default_value=.006 if n=='0937' else .0088;b.default_value=1.15;c.default_value=1.
pairs={n:{}for n in ns}
dd={}
for f in fr:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 for n in ns:
  p,t=get(n);h=selfcheck(tree(p,t),t)
  a,b=t[h[:,0]],t[h[:,1]]
  e=np.linalg.norm(p[a[:,:,None]]-p[b[:,None,:]],axis=-1).min((1,2))>.0005
  for i in h[e]:
   key=tuple(sorted(t[i].flatten().tolist()));pairs[n].setdefault(key,[]).append(f)
  dd[n+'p'+str(f)]=p;dd[n+'t'+str(f)]=t
for n in ns:
 print('NUM',n,len(pairs[n]),flush=True)
 for ix,val in pairs[n].items():print(ix,val)
np.savez(home/'Temp/sleeveexpose5.npz',**dd)
