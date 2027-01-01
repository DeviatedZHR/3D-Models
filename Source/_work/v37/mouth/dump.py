import bpy,numpy as np,sys,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
v=p.parents[1]/'v36'
bpy.ops.wm.open_mainfile(filepath=str(v/'master.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(1)
o=s.objects['S_actor_endminf_face_01_lod0']
R=s.objects['RIG_FEMEND_HEAD']
for obj in (o,s.objects['轮廓 · 下颌描边']):
 print(obj.name,obj.matrix_world)
 print('Keys',[(k.name,round(k.value,3))for k in obj.data.shape_keys.key_blocks if k.value!=1.])
 print('mods',[(m.name,getattr(m,'vertex_group',None),getattr(m,'levels',None)) for m in obj.modifiers])
 print('mouth-related bone influences',[(g.name,len([v for v in obj.data.vertices if any(x.group==g.index and x.weight>.01 for x in v.groups)]))for g in obj.vertex_groups if any(h in g.name.lower()for h in ('jaw','tongue','mouth','brow','lip','teeth','cheek'))])
for m in o.modifiers:
 if m.type=='SUBSURF':m.show_viewport=False
bpy.context.view_layer.update()
a=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
P=np.array([a.matrix_world@v.co for v in a.data.vertices])*1000
M=np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
G=[[ (o.vertex_groups[g.group].name,round(g.weight,4))for g in v.groups if g.weight>.01]for v in o.data.vertices]
F=[(z.material_index,z.vertices[:])for z in o.data.polygons]
(p/'face.json').write_text(json.dumps(dict(P=P.tolist(),M=M.tolist(),F=F,G=G),ensure_ascii=False),'utf8')
print('face_mats',[(m.name,[(t.name,t.type)for t in m.node_tree.nodes]) for m in o.data.materials if m in [o.data.materials[5],o.data.materials[10]]])
print('props',[(q.name,list(q.keys())[:60])for q in [R,o,s.objects['RIG_FEMEND']]])
