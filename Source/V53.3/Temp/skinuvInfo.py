import bpy,numpy as np,sys,os
from pathlib import Path
sys.path.insert(0,str(Path('Tools').resolve()))
sys.dont_write_bytecode=True
bpy.ops.wm.open_mainfile(filepath=str(Path('Temp/all3.blend').resolve()))
sc=next(x for x in bpy.data.scenes if x.get('trial')=='S1')
bpy.context.window.scene=sc;sc.frame_set(0)
o=next(x for x in sc.objects if x.name.endswith(' / 0972'))
bpy.context.view_layer.objects.active=o
o.select_set(True)
m=o.data;print(o.name,len(m.vertices),len(m.polygons),len(m.edges),len(m.loops),len(m.uv_layers),sum(x.use_seam for x in m.edges),sum(x.use_edge_sharp for x in m.edges))
print(bpy.ops.uv.unwrap.__doc__,bpy.ops.uv.pack_islands.__doc__)
import bmesh
bm=bmesh.new();bm.from_mesh(m)
print('boundary',sum(e.is_boundary for e in bm.edges),'nonmanifold',sum(not e.is_manifold for e in bm.edges))
b=[v for v in bm.verts if v.is_boundary];q=np.asarray([v.co[:] for v in b]);print(len(b),q.min(0),q.max(0)) if len(b) else None
for x in ['xatlas','scipy','shapely']:
 try:__import__(x);print('OK',x)
 except:pass
np.savez('Temp/skinuvMesh.npz',v=np.array([v.co[:]for v in m.vertices])*1e3,e=np.array([e.vertices[:]for e in m.edges]),faces=np.array([x.vertices[:]for x in m.polygons],dtype=object),normal=np.array([x.normal[:]for x in m.polygons]),center=np.array([x.center[:]for x in m.polygons])*1000)
