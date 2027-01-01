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

R={};aux={}
for nam,path in [('v37',v.parent/'v37/master.blend'),('v38',v/'release.blend')]:
 s=load(path);states={};aux[nam]=digest(s)
 stat=R[nam]={'scene':s.name,'rig':{o.name:len(o.data.bones)for o in s.objects if o.type=='ARMATURE'}, 'edge':states, 'PMX_armature_on':sum(any(m.type=='ARMATURE' and m.show_render and m.show_viewport for m in o.modifiers)for o in s.objects if o.name.startswith('31 · '))}
 face=sel('S_actor_endminf_face_01_lod0')
 A=stat['face']={}
 for f in [401,440,474,584,664]:
  at(f);A[f]=hashlib.sha256(P(face).round(5).tobytes()).hexdigest()
 for f in [1,70,85,385]+([701,718,727,980]if nam=='v38' else []):
  at(f);o=sel('35 · 肩缝');ids=list(o.data.edges[289].vertices);assert sorted(ids)==[148,153]
  q=P(o)[ids];states[f]=dict(length_mm=np.linalg.norm(q[1]-q[0]),xyz_mm=q.tolist())
 print(nam,stat['scene'],stat['PMX_armature_on'],[round(x['length_mm'],6)for x in states.values()],flush=True)
 if nam=='v38':
  at(701);vis=[o for o in s.objects if o.type=='MESH' and not o.hide_render and len(o.data.vertices)]
  base={o.name:P(o) for o in vis}
  at(980);d={o.name:np.linalg.norm(base[o.name]-P(o),axis=1).max() for o in vis}
  stat.update(rest_max_mm=max(d.values()),rest_per_object_mm=d)
  print('return',len(d),sorted(d.items(),key=lambda a:-a[1])[:3],flush=True)
  bpy.ops.file.report_missing_files()
R['same_face']=R['v37']['face']==R['v38']['face']
R['PMX']={k:[i for i,a in aux['v37'][k].items()if aux['v38'][k].get(i)!=a]for k in aux['v37']}
R['counts']={k:len(t) for k,t in aux['v37'].items()}
R['sha']=aux
print('PMX',R['PMX'],R['counts'],R['same_face'],flush=True)
save('accept',R)
