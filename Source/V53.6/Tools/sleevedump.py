from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
home=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(home/'Tools'),str(home.parent/'V53.5/Tools')]
from build535 import *
from hit535 import tree,selfcheck
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(target535),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='T1')
obs=ids(sc)
ns=['0937','0938','0939']
for n in ns:
 o=obs[n]; print(n,len(o.data.vertices),len(o.data.polygons),[(m.name,m.show_viewport)for m in o.modifiers])
 if o.data.shape_keys:print([a.name for a in o.data.shape_keys.key_blocks][:15])
def get(n):
 o=obs[n];m=o.evaluated_get(dg).data;p=coords(o,dg)
 t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return p,t

for f in [0,37,171,130]:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 dd={}
 for n in ns:
  p,t=get(n);pair=selfcheck(tree(p,t),t)
  dd[n+'p']=p;dd[n+'t']=t;dd[n+'h']=pair
  print(f,n,len(pair))
  if f: continue
  a=t[pair[:,0]];b=t[pair[:,1]]
  nnd=np.linalg.norm(p[a[:,:,None]]-p[b[:,None,:]],axis=-1).min((1,2))
  print('d',nnd.round(3))
  for i in range(min(6,len(a))):print('hit',a[i],b[i],p[a[i]].mean(0).round(1))
 np.savez(home/'Temp'/('sleevedump%d.npz'%f),**dd)
