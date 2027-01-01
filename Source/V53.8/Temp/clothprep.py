import bpy,sys
from pathlib import Path
R8=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(R8/'Tools'),str(R8.parent/'V53.7/Tools')]
from case537 import *
bpy.ops.wm.open_mainfile(filepath=str(next((R7/'Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='K2')
activate(sc,0);oo=ids(sc);src=next(o for o in sc.objects if o.type=='ARMATURE'and len(o.data.bones)>700)
for n in '0937 0938 0939 0940 Dress'.split():
 o=oo[n];print(n,len(o.data.vertices),len(o.data.edges),len(o.evaluated_get(C.evaluated_depsgraph_get()).data.vertices),[(m.type,m.name,m.show_render,m.show_viewport) for m in o.modifiers],np.asarray(o.matrix_world),flush=True)
g=B.node_groups.new('test','GeometryNodeTree')
for name in ['GeometryNodeInputMeshEdgeVertices','GeometryNodeFieldOnDomain','GeometryNodeFieldAtIndex','GeometryNodeInputNamedAttribute','ShaderNodeVectorMath']:
 a=g.nodes.new(name);
 if hasattr(a,'data_type'):a.data_type='FLOAT_VECTOR'
 print(name,[i.name for i in a.inputs],[i.name for i in a.outputs])
