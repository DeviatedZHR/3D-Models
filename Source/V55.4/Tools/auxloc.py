from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((Path(__file__).parent/'move.py').read_text('utf8'))
from mathutils.bvhtree import BVHTree
activate=animate554()
def mesh(o):
 m=evaluate(o)
 d=m.data
 verts=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',verts.ravel())
 verts=verts@np.array(m.matrix_world.to_3x3()).T+np.array(m.matrix_world.translation)
 return verts,[p.vertices[:] for p in d.polygons]
def inspect(o,fr):
 s.frame_set(fr);update()
 p,fi=mesh(o);tree=BVHTree.FromPolygons(p.tolist(),fi)
 arm=ks.evaluated_get(bpy.context.evaluated_depsgraph_get())
 u,e,w=[np.array(arm.pose.bones['DEF-'+n+'.R'].head) for n in ['UpperArm_1','Forearm_1','Wrist']]
 pairs=[(a,b)for a,b in tree.overlap(tree) if a<b and not set(fi[a]).intersection(fi[b])]
 ids=np.unique([ix for ab in pairs for j in ab for ix in fi[j]])
 text=[]
 if len(ids):
  pp=p[ids];delta=np.array([np.linalg.norm(pp-c,axis=1) for c in [u,e,w]])*1000
  text=['nearest',np.bincount(np.argmin(delta,axis=0)),np.percentile(delta,[5,50,95],axis=1).round().T.tolist(),ids.min(),ids.max()]
 return len(pairs),len(ids),text,ids
o=obj('0939')
if 'probe' not in globals():
 print(len(o.data.vertices),len(o.data.polygons),[(m.name,m.type,m.show_render) for m in o.modifiers],len(mesh(o)[0]),[(n.name,n.index)for n in o.vertex_groups],flush=True)
 allids=[]
 for fr in [171,85,120,184,194,198,204,208,212,216,220,224,228,232,236,240,244,248,252,270,300]:
  a,b,t,ix=inspect(o,fr)
  print(fr,a,b,t,flush=True)
  if fr>171:allids.extend(ix.tolist())
 print('ids',sorted(set(allids)))
