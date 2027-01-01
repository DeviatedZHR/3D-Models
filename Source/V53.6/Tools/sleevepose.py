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

for n in ns:
 for m in obs[n].modifiers:
  if m.name.startswith('V53.5'):m.show_viewport=False
for f in [0,13,30,37,111,130,140,171]:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 x,w=get('0972');s=tree(x,w)
 for n in ns:
  p,t=get(n);h=s.overlap(tree(p,t))
  if not h:continue
  i=np.unique(t[np.array(h)[:,1]]);dist=[];pos=[]
  for u in i:
   a,b,c,d=s.find_nearest(p[u]);dist.append(np.dot(p[u]-a,b));pos.append(list(b))
  r=k.v[k.lab==n][i]
  print(f,n,np.round([p[i].mean(0),np.mean(pos,0),np.array(pos)[np.argmin(dist)]],2).tolist())

