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
maps={**{'DEF-Forearm_2.'+j:'Forearm.'+j for j in 'LR'},'DEF-UpperArm_1.R':'UpperArm.R'}
for name in maps.values():
 print('uses',name,[(x.name,len(x.users_scene)) for x in s.objects if x.vertex_groups.get(name)],R.data.bones[name].bbone_segments)
 R.data.bones[name].use_deform=True
for name,rows in target.items():
 for w in rows:
  for k,val in maps.items():
   if k.startswith('DEF-UpperArm')and not name.startswith('31 · 肩袖'):continue
   if k in w:w[val]=w.pop(k)
upd()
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

def write(o,x):
 o.data.vertices.foreach_set('co',np.ascontiguousarray(x,'f').ravel());o.data.update()
for j in range(2):
 a=positions()
 for o in obs:
  local=np.array([x.co[:]for x in o.data.vertices])
  d=A[o.name]-a[o.name]
  points=np.array(o.matrix_world.inverted())[:3,:3]
  write(o,local+d@points.T/1000.)
 upd()
final=test();final['finger_groups']=thumbs()
print(str({k:round(z['max'],5)for k,z in final['enable'].items()}))
(v/'rigidnew.json').write_text(json.dumps(final,indent=1,ensure_ascii=False),'utf8')
lib=runpy.run_path(str(v/'apply.py'));weld=lib['weld']
mirror={}
for part,label in [('inner','白色内袖'),('cuff','阔口袖筒'),('sleeve','连肩长袖'),('buckle','袖箍与星扣')]:
 errors=[]
 for side in 'LR':
  obj='31 · '+label+'.'+side
  for x,w in zip(A[obj],target[obj]):
   row=weld(x*[-1.,1.,1.],'R'if side=='L'else'L',part)
   t={key.replace('.'+side,'.'+('R'if side=='L'else'L')):z for key,z in w.items()}
   errors.append(sum(abs(t.get(k,0.)-row.get(k,0.)) for k in set(t)|set(row)))
 mirror[label]=dict(samples=len(errors),max_weight_difference=max(errors))
(v/'rigidtest.json').write_text(json.dumps(mirror,ensure_ascii=False,indent=1),'utf8')
print(mirror)
Q=R.pose.bones['IK-Wrist.L'];M=Q.matrix_basis.copy()
for move in [(-.14,-.23,-.06),(-.25,-.25,.12),(-.23,-.16,.24),(-.24,-.34,.33)]:
 from mathutils import Vector
 Q.location=R.pose.bones['P-IK-Wrist.L'].matrix.to_3x3().inverted()@Vector(move)
 B=positions()
 a,b=[np.array(R.pose.bones[name].vector.normalized())for name in ['UpperArm.L','Forearm.L']]
 print('angle',round(np.rad2deg(np.arccos(np.clip(a@b,-1,1))),3))
 for name in ['31 · 连肩长袖.L','31 · 袖箍与星扣.L','31 · 阔口袖筒.L','视频补件 · 白色三角肩章']:
  o=s.objects[name];E=np.array([e.vertices[:]for e in o.data.edges])
  l=lambda p:np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)
  j=l(A[name])>.3
  print(name,np.percentile(l(B[name])[j]/l(A[name])[j],[0,5,50,95,100]).round(4))
 Q.matrix_basis=M;upd()
