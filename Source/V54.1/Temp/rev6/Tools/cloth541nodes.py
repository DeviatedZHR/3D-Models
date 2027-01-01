from pathlib import Path
import numpy as np,sys,bpy
R541=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R541.parent/'V53.16/Tools'))
import b16
bpy.ops.wm.open_mainfile(filepath=str(next((R541.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='A1');b16.activate(sc,171)
o=b16.ids(sc)
dg=bpy.context.evaluated_depsgraph_get()
for key in 'Dress 0940 0935 0937 0938 0941 0948 0950'.split():
 me=o[key].data
 print(key,[q.name for q in me.uv_layers],flush=True)
 tree=me.materials[0].node_tree
 for n in tree.nodes:
  if n.type in ('BSDF_PRINCIPLED','EMISSION','BUMP','MIX_SHADER','OUTPUT_MATERIAL'):
   print(n.name,n.type,[(s.name,s.links[0].from_node.name if s.is_linked else str(s.default_value)[:25]) for s in n.inputs if s.name in ('Color','Base Color','Normal','Roughness','Strength','Surface','Fac','Shader')])

