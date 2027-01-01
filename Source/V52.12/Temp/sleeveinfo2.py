import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd()/'Tools'),str(Path.cwd().parent/'V52.11/Tools')]
from core11 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='B3');activate(sc,0);ob=ids(sc);ar=rigof(sc)
ns=['0937','0938','0939','0940','0943','0974']
for n in ns+['0958','0954','0000']:
 o=ob[n];m=o.data
 print(n,o.name,len(m.vertices),len(m.edges),len(m.polygons),np.unique([len(p.vertices)for p in m.polygons],return_counts=True))
 p=morph10.coords(m.vertices)
 print('mods',[(x.name,x.type,getattr(x,'use_deform_preserve_volume',''))for x in o.modifiers])
 if n not in ns:
  print(p.min(0),p.max(0))
  print('vg',[(g.name,sum(1 for v in m.vertices if any(x.group==g.index and x.weight>0 for x in v.groups)))for g in o.vertex_groups if any(any(x.group==g.index and x.weight>0 for x in v.groups)for v in m.vertices)])
  print('attrs',[(a.name,a.domain)for a in m.attributes])
  print('trans',o.matrix_world)
  print('matlist',[(i,g.name)for i,g in enumerate(m.materials)])
for i in [0,1,7,13,20,25,37,85,120,130,150,160]:
 activate(sc,i)
 dg=C.evaluated_depsgraph_get()
 v=ob['0958'].evaluated_get(dg)
 p=morph10.coords(v.data.vertices);print(i,p.min(0).round(0),p.max(0).round(0),[(a.name,round(a.value,2)) for a in (v.data.shape_keys.key_blocks if v.data.shape_keys else [])if a.value])
 for side in 'LR':
  h,e,w=[np.array(ar.pose.bones['DEF-'+b+'.'+side].head)*1000 for b in ['UpperArm_1','Forearm_1','Wrist']]
  print(side,(e-h).round(0),(w-e).round(0),np.linalg.norm(w-h).round(1))

