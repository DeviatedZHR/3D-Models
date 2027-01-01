from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from rig import *
load(D/'Temp'/((args[0] if args else 'trial')+'.blend'))
sc=next(s for s in B.scenes if s['trial']=='RH3T3');C.window.scene=sc;C.view_layer.update()
for n in ['0940','0937']:
 ob=next(o for o in sc.objects if o.type=='MESH' and get(o)==n)
 print(n)
 for nd in ob.data.materials[0].node_tree.nodes:
  if nd.type=='TEX_IMAGE': print('IMAGE',nd.name,nd.image.name,nd.image.size[:])
  print(nd.name,nd.label,'<',','.join([t.from_node.name for i in nd.inputs for t in i.links]))
from mathutils.bvhtree import BVHTree
g=C.evaluated_depsgraph_get();trees={}
for o in sc.objects:
 if 'id524' not in o: continue
 n=o['id524'];m=o.evaluated_get(g).data
 m.calc_loop_triangles();p=np.array([v.co[:]for v in m.vertices])*1000;f=np.array([v.vertices[:]for v in m.loop_triangles])
 trees[n]=(BVHTree.FromPolygons(p,f,all_triangles=True),p,f)
for i,j in [('0948','Metal'),('0949','Metal'),('0948','0950'),('0950','Metal'),('0949','0949'),('0948','0948'),('0950','0950')]:
 a,p,f=trees[i];b,q,h=trees[j]
 u=np.array([(x,y) for x,y in a.overlap(b) if i!=j or (x<y and not set(f[x])&set(f[y]))])
 if len(u):
  l=p[f[u[:,0]]].mean(1)
  print(i,j,len(l),l.min(0),l.max(0))
  print(np.round(l[::max(1,len(l)//6)],1))
