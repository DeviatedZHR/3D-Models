"""Read actual V40 FBXs through Blender's empty-scene FBX importer. Emit evaluated triangles, not images."""
from pathlib import Path
import bpy,sys,json,numpy as np
p=Path(__file__).resolve().parent; source=p.parents[1]/'Project/Assets/Keystone/Source'
data=p/'Geometry';data.mkdir(exist_ok=True)
def scene(f):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.render.fps=24
 bpy.ops.import_scene.fbx(filepath=str(source/(f+'.fbx')),use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
 s.frame_set(1 if f=='Keystone'else 701)
 return s
def extract(s,F):
 R=s.objects['Keystone'];head=R.pose.bones['DEF-Head']
 D=np.array(R.matrix_world@head.matrix@head.bone.matrix_local.inverted()@R.matrix_world.inverted())
 s.frame_set(F);dg=bpy.context.evaluated_depsgraph_get()
 E=R.evaluated_get(dg);h=E.pose.bones['DEF-Head']
 k=np.array(E.matrix_world@h.matrix@h.bone.matrix_local.inverted()@E.matrix_world.inverted())
 def world(n):return np.array((E.matrix_world@E.pose.bones[n].matrix).translation)
 groups={};total=0
 for o in s.objects:
  if not o.name.startswith('Game_') or o.type!='MESH':continue
  e=o.evaluated_get(dg);m=e.data;w=np.array(e.matrix_world)
  p3=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p3.ravel())
  n3=np.empty((len(m.loops),3),'f');m.corner_normals.foreach_get('vector',n3.ravel())
  uv=np.zeros((len(m.loops),2),'f')
  if m.uv_layers:m.uv_layers.active.data.foreach_get('uv',uv.ravel())
  m.calc_loop_triangles();tr=m.loop_triangles
  vi=np.empty((len(tr),3),'i');li=np.empty_like(vi);mi=np.empty(len(tr),'i')
  tr.foreach_get('vertices',vi.ravel());tr.foreach_get('loops',li.ravel());tr.foreach_get('material_index',mi)
  xyz=(p3@w[:3,:3].T+w[:3,3]);n3=n3@np.linalg.inv(w[:3,:3])
  n3/=np.maximum(np.linalg.norm(n3,axis=1,keepdims=True),1e-9)
  attr=np.concatenate((xyz[vi],n3[li],uv[li]),axis=-1).astype('f')
  for id in np.unique(mi):
   slot=m.materials[id].name
   if slot[0]!='K' or not slot[1:3].isdigit():raise RuntimeError((o.name,slot))
   groups.setdefault(slot,[]).append(attr[mi==id]);total+=int((mi==id).sum())
 a={n:np.concatenate(v)for n,v in groups.items()}
 a['head']=np.stack((k[:3,0],k[:3,2],-k[:3,1],world('DEF-Head')))
 a['face']=(k@np.array([0.,-.055,1.527,1.]))[:3]
 a['torso']=world('DEF-RibCage');a['pelvis']=world('DEF-Spine')
 a['handL']=world('DEF-Wrist.L');a['handR']=world('DEF-Wrist.R')
 print('mesh',F,total,len(a)-6,a['face'],flush=True)
 return a
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
 frames=[int(x)for x in args]or[1,750,844,915,1000,1058,1065,1192]
 if 1 in frames:np.savez(data/'1.npz',**extract(scene('Keystone'),1))
 if any(f>700 for f in frames):
  s=scene('Full')
  for F in frames:
   if F>700:np.savez(data/(str(F)+'.npz'),**extract(s,F))
