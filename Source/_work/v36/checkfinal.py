import bpy,json,numpy as np,sys,math,hashlib,collections
from pathlib import Path
from mathutils import Matrix
p=Path(__file__).resolve().parent
source=p/'candidate.blend'
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;bpy.context.view_layer.update();return s
def extra(s):
 return {q.name:sorted(o.name for o in q.objects) for q in bpy.data.scenes if q!=s}
sc=load(p.parent/'v35/master.blend');other=extra(sc)
s=load(source);rig=s.objects['RIG_FEMEND']
assert extra(s)==other
ref=np.load(p/'start.npz')
pmx=sorted(n for n in ref.files if n.startswith('31 · '))
def snapshot(names):
 dg=bpy.context.evaluated_depsgraph_get()
 def pos(n):
  obj=s.objects[n].evaluated_get(dg);P=np.empty((len(obj.data.vertices),3),'f');obj.data.vertices.foreach_get('co',P.ravel());M=np.array(obj.matrix_world)
  return (P.astype(float)@M[:3,:3].T+M[:3,3])*1000.
 return {k:pos(k)for k in names}
def summary(x):
 return [float(np.mean(x)),float(np.percentile(x,95)),float(np.max(x)),int(np.argmax(x))]
s.frame_set(1);P=snapshot(pmx)
a={};err=[]
for n,co in P.items():
 d=np.linalg.norm(co-ref[n],axis=1);q=summary(d)
 changed=any(t in n for t in ['挂领刺绣','立领与'])
 a[n]=dict(mean=q[0],p95=q[1],max=q[2],index=q[3],V35_mm=ref[n][q[3]].tolist(),V36_mm=co[q[3]].tolist(),over_05=int((d>.5).sum()),over_1=int((d>1).sum()),designed=changed)
 if not changed:err.extend(d.tolist())
names=pmx+['手掌与前臂.L','手掌与前臂.R','视频补件 · 白色三角肩章','35 · 肩缝 · 肩袖与开襟内侧衔接']
result={};baseline=snapshot(names)
for side in 'LR':
 b=rig.pose.bones['FK-Finger_Thumb1.'+side];M=b.matrix_basis.copy()
 for axis in 'XYZ':
  b.matrix_basis=M@Matrix.Rotation(math.radians(20),4,axis);bpy.context.view_layer.update()
  actual=snapshot(names);result[side+axis]={n:summary(np.linalg.norm(actual[n]-baseline[n],axis=1))for n in names}
  b.matrix_basis=M;bpy.context.view_layer.update()
assert all(v['手掌与前臂.'+key[0]][2]>1. for key,v in result.items()),[v['手掌与前臂.'+key[0]][2]for key,v in result.items()]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
A={'sha256':sha(source),'V35':sha(p.parent/'v35/master.blend'),'other_scenes':{k:len(a)for k,a in other.items()},'per_item':a,'unchanged_pieces_stats':summary(err),'sample_count':len(err),'test_axes':result}
(p/'verification.json').write_text(json.dumps(A,ensure_ascii=False,indent=1),'utf8')
print('A',A['unchanged_pieces_stats'],'TEST',[(k,round(v['手掌与前臂.'+k[0]][2],3),max(v[n][2]for n in pmx)) for k,v in result.items()])
for f in [149,161,169]:
 s.frame_set(f)
 print(f, [(n, np.round(rig.pose.bones['DEF-Finger_'+n+'.L'].tail[:],3).tolist())for n in ('Index1','Pinky1','Index3','Thumb1','Thumb3')])
print('SAVED')
