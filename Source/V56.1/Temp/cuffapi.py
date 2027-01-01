import bpy,re,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(next((base.parent/'V56/Blender').glob('*.blend'))),load_ui=False,use_scripts=False)
s=next(q for q in bpy.data.scenes if q.get('trial')=='B1');bpy.context.window.scene=s
s.frame_set(354)
arm=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
obj={re.sub(r'\.\d{3}$','',o.name[5:]):o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('K2 / ')}
def geo(k):
 o=obj[k].evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=o.data;v=np.empty((len(m.vertices),3),'f');t=np.empty((len(m.loop_triangles),3),'i')
 m.vertices.foreach_get('co',v.ravel());m.loop_triangles.foreach_get('vertices',t.ravel())
 return v.astype(float),t
def tree(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def f(v):return np.round(v*1000,2)
groups=['0935','0936','0972','0941','0942','0938','0939']

g=bpy.data.node_groups.new('R1x','GeometryNodeTree')
for t in ['GeometryNodeSampleNearestSurface','GeometryNodeProximity','GeometryNodeFieldOnDomain','GeometryNodeSampleIndex','GeometryNodeSeparateGeometry','GeometryNodeInputNamedAttribute']:
 n=g.nodes.new(t)
 if hasattr(n,'data_type')and not t.endswith('Attribute'):n.data_type='FLOAT_VECTOR'
 print(t,[(i.name,i.enabled) for i in n.inputs],[(o.name,o.enabled)for o in n.outputs])
o=obj['0972'].evaluated_get(bpy.context.evaluated_depsgraph_get())
for side in ('L','R'):
 idx=o.vertex_groups['DEF-Forearm_2.'+side].index
 print([(i,round(g.weight,2))for i,v in enumerate(o.data.vertices)for g in v.groups if g.group==idx and g.weight>.01][:50])
