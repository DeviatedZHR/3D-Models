"""Blender only, read selected components in referenced local files. Never exports mesh data."""
import bpy,numpy as np,json,hashlib,collections
from pathlib import Path
P=Path(__file__).resolve().parent
out={}
for model,labels in [('Endministrator-F',['S_actor_endminf_cloth_01_lod0']),('Perlica',['S_actor_pelica_body_01_lod0','S_actor_pelica_cloth_04_lod0'])]:
 src=P.parents[1]/'References'/(model+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 print(model,flush=True)
 rec=out[model]=dict(file=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),meshes={o.name:len(o.data.polygons)for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('S_actor_')},objects={})
 print(list(rec['meshes'].keys())[:24],flush=True)
 for key in labels:
  o=bpy.data.objects[key];m=o.data;A=o.find_armature();mm=o.matrix_world
  print(o.name, len(m.vertices),len(m.polygons),o.scale[:],o.dimensions[:],A.name if A else None,flush=True)
  V=np.array([mm@v.co for v in m.vertices]);F=[tuple(t.vertices)for t in m.polygons]
  groups=[g.name for g in o.vertex_groups]
  adj=[[]for _ in V]
  for i,inds in enumerate(F):
   for v in inds:adj[v].append(i)
  remain=set(range(len(F)));dims=[]
  while remain:
   Q={remain.pop()};ids=set();C=set()
   while Q:
    i=Q.pop();C.add(i)
    for v in F[i]:
     if v not in ids:ids.add(v);Q.update(set(adj[v])-C)
   remain-=C
   iset=sorted(ids)
   weights=collections.Counter(groups[g.group]for i in iset for g in m.vertices[i].groups if g.weight>.0001)
   dims.append(dict(vertices=len(ids),polygons=len(C),z=(V[iset].min(0)*1000).round(1).tolist()+(V[iset].max(0)*1000).round(1).tolist(),weights=dict(weights.most_common(40)),sides=dict(collections.Counter(len(F[i]) for i in C)),materials=dict(collections.Counter(m.materials[m.polygons[i].material_index].name for i in C))))
  dims.sort(key=lambda x:-x['polygons']);rec['objects'][key]=dims[:16]
  for c in dims[:8]:print(c['vertices'],c['polygons'],c['z'],list(c['weights'])[:8],c['sides'],flush=True)
 (P/'inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')

