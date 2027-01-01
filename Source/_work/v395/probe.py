import sys,bpy,json,math,hashlib,numpy as np,runpy,os
from mathutils import Vector,Matrix,Euler,Quaternion
from math import radians as d,sin,cos
from mathutils.bvhtree import BVHTree
from pathlib import Path
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1);return s
def at(i):
 s.frame_set(i);bpy.context.view_layer.update()
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def save(n,D):(v/(n+'.json')).write_text(json.dumps(D,ensure_ascii=False,indent=1,default=float),'utf8')
def mod(n):return runpy.run_path(str(v/(n+'.py')))
def digest(s):
 h=lambda b:hashlib.sha256(b).hexdigest()
 d={}
 for o in s.objects:
  if not o.name.startswith('31 · '):continue
  m=o.data;a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
  cols=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',cols)
  tex=[]
  for t in m.uv_layers:
   l=np.empty((len(m.loops),2),'f');t.data.foreach_get('uv',l.ravel());tex.append(h(l.tobytes()))
  d[o.name]=[len(m.vertices),len(m.polygons),h(a.tobytes()),tex,h(cols.tobytes()),[t.name for t in m.materials]]
 return dict(pieces=d,images={i.name:h(i.packed_file.data)for i in bpy.data.images if i.packed_file},source={t.name:h(t.as_string().encode('utf8'))for t in bpy.data.texts if t.name.startswith('31W')})



s=load(v.parent/'v385/B.blend')
at(1)
for o in s.objects:
 if o.type=='MESH'and not o.hide_render:
  m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  print(o.name,len(o.data.vertices),len(m.vertices),','.join(z.type for z in o.modifiers if z.show_viewport),','.join(q.name for q in o.data.materials if q)[:42],flush=True)
r=s.objects['RIG_FEMEND'];B=r.pose.bones
print('bones', [k for k in B.keys() if any(n in k for n in ['UpperArm','ForeArm','Wrist','Clavicle','Shoulder'])][:70])
for o in s.objects:
 if o.name.startswith('31 · 阔口袖筒.L'):
  print(o.name,[(g.name)for g in o.vertex_groups],np.array(o.matrix_world))
  print(P(o).min(0),P(o).max(0),[k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else None)
for f in [740,844,915,920,944,1000,1065,1192]:
 at(f)
 print(f,[(k,np.round(np.array(B[k].head)*1000,1).tolist())for k in ['UpperArm.L','IK-Wrist.L','IK-Wrist.R','FK-Chest','FK-Neck','Thigh.L','FK-Head']])
s=load(v.parents[1]/'References/Perlica.blend')
print('PERLICA',len(s.objects),len(bpy.data.actions))
for o in s.objects:
 if o.type=='ARMATURE':
  print(o.name,len(o.data.bones),len(o.pose.bones),sum(len(b.constraints)for b in o.pose.bones),flush=True)
  save('pelica'+str(len(o.data.bones)),[b.name for b in o.data.bones])
print([a.name for a in bpy.data.actions][:10])
