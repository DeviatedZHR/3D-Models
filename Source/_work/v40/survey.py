import bpy,sys,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(next(p.parents[1].glob('*-V39.6-*.blend'))),use_scripts=False,load_ui=False)
s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
out=[]
for o in s.objects:
 if o.type not in ('MESH','CURVE','ARMATURE'):continue
 e=o.evaluated_get(dg)
 if o.type=='ARMATURE':
  print('ARM',o.name,len(o.data.bones),o.parent,o.parent_bone,o.matrix_world,flush=True);continue
 m=e.to_mesh()
 sk=getattr(o.data,'shape_keys',None)
 u=set(g.group for x in m.vertices for g in x.groups if g.weight>.00001)
 out.append(dict(n=o.name,type=o.type,hide=o.hide_render,hidev=o.hide_get(),raw=len(o.data.vertices)if o.type=='MESH' else -1,v=len(m.vertices),t=len(m.loop_triangles),mats=[a.name if a else None for a in m.materials],uv=[a.name for a in m.uv_layers],keys=[(k.name,k.value)for k in sk.key_blocks]if sk else [],par=str(o.parent.name if o.parent else '')+' '+o.parent_bone,mods=[(a.type,a.show_viewport,a.show_render,getattr(a,'levels',''),getattr(a,'render_levels',''),str(getattr(a,'object','')))for a in o.modifiers],groups=[x.name for x in o.vertex_groups if x.index in u],world=np.array(o.matrix_world).round(5).tolist(),attrs=[a.name for a in m.attributes],constraints=[a.name for a in o.constraints]))
 e.to_mesh_clear()
(p/'survey.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')
print('frames',len(s.objects),[(o.name,o.type)for o in s.objects if '37' in o.name and o.type=='EMPTY'])
print([(i.name,i.size[:],i.filepath,bool(i.packed_file)) for i in bpy.data.images])
