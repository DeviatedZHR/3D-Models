"""Offline parser test input only. Cold Blender import reorders points and splits per UV; no Unity engine involved."""
from pathlib import Path
import bpy,struct,numpy as np,json,hashlib,os
p=Path(__file__).resolve().parent;u=p.parents[1]/'Project/Assets/Keystone/Source'
q=p/'Transient';q.mkdir(exist_ok=True)
src=json.loads((p/'summary.json').read_text('utf8'))
assert hashlib.sha256((u/'Full.fbx').read_bytes()).hexdigest()==src['FullFBX']
def put(i):h.write(struct.pack('<i',i))
def v(x):h.write(np.ascontiguousarray(x,dtype='<f4').tobytes())
def st(n):
 b=n.encode();put(len(b));h.write(b)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.fps=24
bpy.ops.import_scene.fbx(filepath=str(u/'Full.fbx'),use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
rig=s.objects['Keystone'];bones=list(rig.data.bones)
objs=[o for o in s.objects if o.name.startswith('Game_')]
dg=bpy.context.evaluated_depsgraph_get()
def axes(X):
 return np.asarray(X)[..., [0,2,1]]*np.array([-1.,1.,-1.])
def world(me,matrix):
 x=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',x.ravel())
 t=np.array(matrix)
 return axes(x@t[:3,:3].T+t[:3,3])
picks={};rng=np.random.default_rng(8041)
with (q/'cold.bin').open('wb')as h:
 put(len(bones))
 for b in bones:
  st(b.name);st(b.parent.name if b.parent else 'Keystone');v(axes((rig.matrix_world@b.matrix_local).translation))
 put(len(objs))
 for o in objs:
  st(o.name);mesh=o.data;uv=mesh.uv_layers.active
  sk=mesh.shape_keys
  keys=[a.name for a in list(sk.key_blocks)[1:]]if sk else []
  put(len(keys))
  for key in keys:st(key)
  vs=world(o.data,o.matrix_world);points=[set()for i in vs]
  if uv:
   for a,d in zip(mesh.loops,uv.data):points[a.vertex_index].add(tuple(d.uv))
  verts=[(i,x)for i,y in enumerate(points)for x in (sorted(y)if y else [(0.,0.)])]
  rng.shuffle(verts)
  pix=np.array([i for i,x in verts])
  picks[o.name]=pix
  put(len(verts));v(vs[pix]);v(np.array([x for i,x in verts]))
  for j in pix:
   weights=[(rig.data.bones.find(o.vertex_groups[g.group].name),float(g.weight))for g in mesh.vertices[j].groups if g.weight>1.e-7]
   put(len(weights))
   for i,w in weights:put(i);v(w)
 for t in range(701,1277):
  s.frame_set(t);put(t);v(axes([(rig.matrix_world@rig.pose.bones[b.name].matrix).translation[:]for b in bones]))
  for o in objs:
   e=o.evaluated_get(dg);v(world(e.data,e.matrix_world)[picks[o.name]])
   if o.data.shape_keys:v([k.value*100.0 for k in list(o.data.shape_keys.key_blocks)[1:]])
  if t%100==0:print('sampled',t,flush=True)
print('cold',sum(map(len,picks.values())),flush=True)

