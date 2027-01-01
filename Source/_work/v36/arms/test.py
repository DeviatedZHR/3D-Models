from mathutils import Matrix
import runpy,math,sys
from pathlib import Path
v=Path(__file__).resolve().parent
exec((v/'probe.py').read_text('utf8').split('for b in R.pose.bones:')[0])
def upd():
 bpy.context.view_layer.update()
def positions():
 upd(); return {o.name:coords(o) for o in obs}
def dstat(src,dst):
 out={}
 for name,x in src.items():
  delta=np.linalg.norm(x-dst[name],axis=1)
  out[name]=dict(mean=float(delta.mean()),p95=float(np.percentile(delta,95)),max=float(delta.max()),arg=int(delta.argmax()))
 return out
A=positions()
def test():
 base=positions();th={}
 for sign in ['L','R']:
  bone=R.pose.bones['FK-Finger_Thumb1.'+sign];M=bone.matrix_basis.copy()
  for axis in ['X','Y','Z']:
   bone.matrix_basis=M@Matrix.Rotation(math.radians(20),4,axis)
   new=positions()
   gap=dstat(base,new)
   th[sign+axis]=gap
   print(sign+axis,str({k:round(r['max'],4)for k,r in gap.items()if r['max']>.0001}))
   bone.matrix_basis=M;upd()
 return dict(enable=dstat(A,base),thumb=th,return_pose=dstat(base,positions()))
def thumbs():
 ret={}
 for o in obs:
  grps={g.index:g.name for g in o.vertex_groups if 'Finger' in g.name}
  values=np.array([sum(g.weight for g in x.groups if g.group in grps)for x in o.data.vertices])
  ret[o.name]=dict(count=int((values>1e-7).sum()),max=float(values.max()))
 return ret
for o in obs:
 for m in o.modifiers:
  if m.type=='ARMATURE':m.show_render=m.show_viewport=True
initial=test();initial['finger_groups']=thumbs()
print(str({k:round(z['max'],3)for k,z in initial['enable'].items()}))
(v/'old.json').write_text(json.dumps(initial,indent=1,ensure_ascii=False),'utf8')
if '--final' not in sys.argv:sys.exit(0)
for o in obs:
 for m in o.modifiers:
  if m.type=='ARMATURE':m.show_render=m.show_viewport=False
upd()
target=runpy.run_path(str(v/'apply.py'))['weights'](s)
matrices={q.name:np.array(R.matrix_world @ q.matrix @ q.bone.matrix_local.inverted() @ R.matrix_world.inverted())for q in R.pose.bones}
for o in obs:
 W=target[o.name];names=sorted(set(name for w in W for name in w));o.vertex_groups.clear()
 for name in names:
  assert R.data.bones[name].use_deform
  vg=o.vertex_groups.new(name=name)
  for j,q in enumerate(W):
   if name in q:vg.add([j],q[name],'REPLACE')
 T=np.stack([sum(v*matrices[n]for n,v in w.items())for w in W])
 A0=A[o.name]/1000.
 B=np.linalg.solve(T, np.c_[A0,np.ones(len(A0))][:,:,None])[:,:,0]@np.array(o.matrix_world.inverted()).T
 o.data.vertices.foreach_set('co',np.ascontiguousarray(B[:,:3],'f').ravel());o.data.update()
 m=next((m for m in o.modifiers if m.type=='ARMATURE'),None) or o.modifiers.new('rig','ARMATURE')
 m.object=R;m.show_render=m.show_viewport=True
upd()
final=test();final['finger_groups']=thumbs()
print(str({k:round(z['max'],5)for k,z in final['enable'].items()}))
(v/'new.json').write_text(json.dumps(final,indent=1,ensure_ascii=False),'utf8')
