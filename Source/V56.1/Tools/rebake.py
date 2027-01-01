"""Recompute R1 hem and wing inertia from edited R1 motion/path Actions with their original timing.
Offline Blender, no auto-execution. -- path.blend [new_path.blend]. Omit the output for a round trip check.
Uses Action-space samples, not constraints, retimed NLA or layered edits. Static waist ease keys stay intact.
"""
from pathlib import Path
import sys,bpy,math,json,hashlib,numpy as np
from mathutils import Vector,Quaternion,Euler
base=Path(__file__).resolve().parents[1]
cmd=sys.argv[sys.argv.index('--')+1:]
srcfile=Path(cmd[0]).resolve(strict=True)
out=Path(cmd[1]).resolve() if len(cmd)>1 else None
if out:assert not out.exists() and out.suffix=='.blend' and base in out.parents
bpy.ops.wm.open_mainfile(filepath=str(srcfile),load_ui=False,use_scripts=False)
s=next(q for q in bpy.data.scenes if q.get('trial')=='B1')
bpy.context.window.scene=s
saved=s.frame_current
s.frame_set(354)
assert s.render.fps==24 and s.render.fps_base==1
for name in ('actions','xpbd'):exec((base/'Tools'/(name+'.py')).read_text('utf8'))
rig=np.load(base/'Tools/rig.npz')
A=src.pose.bones
def rot(n):return A[n].bone.matrix_local.to_quaternion()
def delta(n):return (A[n].matrix.to_quaternion()@rot(n).inverted()).normalized()
def pack(kind):
 action=bpy.data.actions['R1 · '+kind+' / '+row['name']]
 bag=action.layers[0].strips[0].channelbags[0]
 assert tuple(action.frame_range)==(0.,float(count-1))
 return {(c.data_path,c.array_index):c for c in bag.fcurves}
def series(curves,path,m):
 return np.array([[curves[path,j].evaluate(i)for j in range(m)]for i in range(count)])
def net(n):
 q=rot(n)
 return [q@Quaternion(v).normalized()@q.inverted()for v in series(pose,A[n].path_from_id('rotation_quaternion'),4)]
def enforce(c,path,values):
 err=0.
 for j,v in enumerate(values.T):
  fc=c[path,j]
  assert len(fc.keyframe_points)==count
  before=np.array([fc.evaluate(i) for i in range(count)])
  err=max(err,float(abs(before-v).max()))
  if out:
   fc.keyframe_points.foreach_set('co',np.column_stack((np.arange(count),v)).astype('f').ravel());fc.update()
 return err
group=next(m.node_group for o in s.objects if o.name.startswith('B1 / Dress') for m in o.modifiers if m.name.startswith('Q1 · 步幅'))
nodes={n.label:n for n in group.nodes}
report=[]
for row in json.loads(s['R1_clips']):
 count=row['end']-row['start']+1
 path=pack('路径');pose=pack('动捕')
 root=series(path,'location',3);yaw=np.unwrap(series(path,'rotation_euler',3)[:,2])
 pel=np.array([np.array(v.to_matrix())for v in net('下半身')])
 ch=np.array([np.array((a@b@c).to_matrix())for a,b,c in zip(net('上半身'),net('上半身1'),net('上半身2'))])
 legs=np.zeros((count,2,3));shoulder=np.zeros((count,2,3))
 for h,(side,lr) in enumerate(zip('左右','LR')):
  a,b,c,_=map(Vector,rig['leg'+lr]);v=(b-a).normalized()
  t=(A[side+'ひじ'].head-A[side+'腕'].head).normalized()
  for i,(foot,clav,arm)in enumerate(zip(net(side+'足'),net(side+'肩'),net(side+'腕'))):
   legs[i,h]=pel[i]@np.array(foot@delta(side+'足').inverted()@v)
   shoulder[i,h]=ch[i]@np.array(clav@arm@delta(side+'腕').inverted()@t)
 hem,wing,stats=proxy(dict(root=root,yaw=yaw,pel=pel,chest=ch,legs=legs,shoulder=shoulder))
 cloth=pack('衣摆');wings=pack('羽饰')
 err_h=max(enforce(cloth,nodes['惯性 · '+name].inputs[k].path_from_id('default_value'),hem[:,j,k,None])for j,name in enumerate(['左前','右前','左后','右后'])for k in range(3))
 err_w=0.
 for name,v in wing.items():
  bone=ks.pose.bones[name];g=bone.bone.matrix_local.to_quaternion()
  Q=np.array([tuple(g.inverted()@Euler(tuple(a),'XYZ').to_quaternion()@g)for a in v])
  Q[1:]*=np.cumprod(np.where((Q[1:]*Q[:-1]).sum(1)<0,-1.,1.))[:,None]
  err_w=max(err_w,enforce(wings,bone.path_from_id('rotation_quaternion'),Q))
 stats.update(max_hem_change_mm=1000*err_h,max_wing_quaternion_change=err_w,**row)
 report.append(stats);print('inertia',row['name'],1000*err_h,err_w,flush=True)
s.frame_set(saved)
if out:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
else:
 doc=dict(file=srcfile.name,sha256=hashlib.sha256(srcfile.read_bytes()).hexdigest(),comparison=report)
 (base/'Audit'/('inertia-'+srcfile.stem+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
