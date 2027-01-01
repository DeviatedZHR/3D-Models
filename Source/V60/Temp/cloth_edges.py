from pathlib import Path
exec((Path('D:/model/V60/Tools')/'base.py').read_text('utf8').replace("base=Path(__file__).resolve().parents[1]","base=Path('D:/model/V60')"))
import re
rows=[]
for o in s.objects:
 if o.type!='MESH':continue
 wing={g.index:g.name for g in o.vertex_groups if 'Wing' in g.name}
 a=re.match('K2 / ([0-9]{4})',o.name)
 if not wing and not (a and 600<=int(a[1])<851):continue
 b=evaluate(o);m=b.data
 w=np.array(b.matrix_world);v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 if not len(v):continue
 p=v@w[:3,:3].T+w[:3,3]
 wt={}
 for x in o.data.vertices:
  for g in x.groups:
   if g.group in wing and g.weight>.0001:
    bone=wing[g.group];wt[bone]=[1+wt.get(bone,[0,0])[0],round(g.weight+wt.get(bone,[0,0])[1],4)]
 if not wt and not (a and 600<=int(a[1])<851):continue
 rows.append([o.name,len(v),o.hide_render,o.hide_viewport,o.hide_get(),wt,np.round(p.min(0),4).tolist(),np.round(p.max(0),4).tolist(),np.round(w,4).tolist(),[g.name for g in o.vertex_groups][:8],[g.name for g in o.modifiers],[(g.material.name if g.material else '')for g in o.material_slots]])
(base/'Temp/clothEdges.json').write_text(json.dumps(rows,ensure_ascii=False),'utf8')
print(len(rows),flush=True)
