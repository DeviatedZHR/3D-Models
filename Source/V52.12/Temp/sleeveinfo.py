import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd()/'Tools'),str(Path.cwd().parent/'V52.11/Tools')]
from core11 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='B3');activate(sc,0);ob=ids(sc);ar=rigof(sc)
ns=['0937','0938','0939','0940','0943','0974']
for n in ns:
 o=ob[n];m=o.data
 print(n,o.name,len(m.vertices),len(m.edges),len(m.polygons),np.unique([len(p.vertices)for p in m.polygons],return_counts=True))
 p=morph10.coords(m.vertices);print(p.min(0),p.max(0))
 print('mods',[(x.name,x.type,getattr(x,'vertex_group',''))for x in o.modifiers])
 print('uv',list(m.uv_layers.keys()),m.has_custom_normals)
 if m.shape_keys: print('shape',[(k.name,round(k.value,3))for k in m.shape_keys.key_blocks])
 print('vg',[(g.name,sum(1 for v in m.vertices if any(x.group==g.index and x.weight>0 for x in v.groups)))for g in o.vertex_groups if any(any(x.group==g.index and x.weight>0 for x in v.groups)for v in m.vertices)])
 print('attrs',[(a.name,a.domain)for a in m.attributes])
 print('trans',o.matrix_world)
 print('matlist',[(i,g.name)for i,g in enumerate(m.materials)])

