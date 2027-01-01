"""Empty scene FBX slot and coordinate calibration audit."""
from pathlib import Path
import sys,bpy,json,csv,numpy as np
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
import triangles as tri
lookup={a['slot']for a in csv.DictReader((tri.source/'Materials.csv').read_text('utf-8-sig').splitlines())}
allmodels={}
for name in ['Full','Keystone']:
 s=tri.scene(name)
 rig=s.objects['Keystone']
 groups={};w=set();u=set()
 refs=['DEF-UpperArm_1.L','DEF-UpperArm_1.R','DEF-Head','DEF-Spine']
 for obj in s.objects:
  if obj.type!='MESH':continue
  mesh=obj.data
  mat=[m.name if m else None for m in mesh.materials]
  if not set(mat)<=lookup or not obj.name.startswith('Game_'):print('UNEXPECTED SLOT',obj.name,mat)
  used=set(m.group for v in mesh.vertices for m in v.groups if m.weight>0)
  w.update(obj.vertex_groups[i].name for i in used)
  groups[obj.name]=[mat,len(mesh.vertices),sorted(set(m.material_index for m in mesh.polygons))]
  u.update(mat[i]for i in groups[obj.name][2])
 assert len(groups)==131 and u==lookup,(len(groups),u-lookup,lookup-u)
 def pos(n):return np.array((rig.matrix_world@rig.data.bones[n].matrix_local).translation)
 a,b,h,v=[pos(n)for n in refs]
 assert set(refs)<=w,set(refs)-w
 wv=h-.5*(a+b);vv=h-v
 unit=lambda d:d/np.linalg.norm(d)
 x=unit(a-b);z=unit(vv+1.33188*wv);z=unit(z-x*(x@z))
 q=wv-.22819*vv;front=unit(q-x*(x@q)-z*(z@q))
 align=np.array([x,z,front]);correct=np.array([[1,0,0],[0,0,1],[0,-1,0]])
 delta=np.degrees(np.arccos(np.clip((correct*align).sum(axis=1),-1,1)))
 allmodels[name]=dict(renderers=groups,slots=len(u),calibrate=refs,axis=align.tolist(),angle_error_deg=delta.tolist(),scale=float(np.dot(vv,z)/.540543))
 print(name,len(groups),len(u),len(w),delta,flush=True)
assert allmodels['Full']['renderers']==allmodels['Keystone']['renderers']
(p/'SlotProbe.json').write_text(json.dumps(allmodels,indent=1),'utf8')
