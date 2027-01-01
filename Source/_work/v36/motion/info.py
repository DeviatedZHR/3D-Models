import bpy,json,numpy as np,math,sys,runpy
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion,Euler
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v35/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
bpy.context.view_layer.update()
R=s.objects['RIG_FEMEND'];B=R.pose.bones
def f(x):return [round(t,4) for t in x]

print('ROOT',R.matrix_world,R.animation_data,s.frame_current,s.frame_start,s.frame_end)
if R.animation_data:print('ACTION',R.animation_data.action,len(R.animation_data.drivers))
def data(b):
 return dict(n=b.name,p=b.parent.name if b.parent else '',h=f(R.matrix_world@b.head),t=f(R.matrix_world@b.tail),
  xyz=np.array(b.matrix)[:3,:3].round(4).tolist(),rot=b.rotation_mode,
  l=f(b.location),q=f(b.matrix_basis.to_quaternion()),sc=f(b.scale),cn=[(q.name,q.type,getattr(q,'subtarget',''),round(q.influence,3)) for q in b.constraints],props={k:str(b[k])for k in b.keys()})
(p/'bones.json').write_text(json.dumps({b.name:data(b)for b in B},ensure_ascii=False),'utf8')

