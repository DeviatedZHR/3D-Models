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


s=load(v.parent/'v38/master.blend')
s.frame_end=1160;s.frame_start=701;at(980)
r=s.objects['RIG_FEMEND'];B=r.pose.bones
c=s.objects['37 · 表情与视线']
for o,n in [(r,'39 · FK · 体转与急停'),(c,'39 · 视线与短眨')]:
 a=o.animation_data.action;a.use_fake_user=True;o.animation_data.action=a.copy();o.animation_data.action.name=n
def H(f,w,e):
 t=min(1.,max(0.,(f-w)/(e-w)));return t*t*(3-2*t)
def pulse(f):
 return H(f,1004,1016)-1.76*H(f,1028,1042)+.76*H(f,1053,1064)
names=[('FK-Spine',.21,0),('FK-RibCage',.43,0),('FK-Chest',.36,0),('FK-Neck',.61,.31),('FK-Head',.68,.69)]
orig={n:B[n].rotation_quaternion.copy() for n,a,b in names}
for f in range(981,1161):
 angle=pulse(f)
 for n,w,u in names:
  q=B[n];q.rotation_quaternion=orig[n]@Euler((d(3.2*u*angle),d(angle*(11*w+24*u)),d(2*u*angle)),'XYZ').to_quaternion()
  q.keyframe_insert(data_path='rotation_quaternion',frame=f,group=n)
 for nm,val in [('gazeX',-.42*pulse(f+3)),('blink',sum(H(f,k,k+2)-H(f,k+2,k+5)for k in [1005,1031,1060,1117]))]:
  c[nm]=val;c.keyframe_insert(data_path='["'+nm+'"]',frame=f)
for k,f in [('静定',981),('起转',1004),('左停',1016),('反转',1028),('右停',1042),('回中',1064),('风起',1066),('风停',1115),('衰减',1131),('复位',1160)]:s.timeline_markers.new('39 · '+k,frame=f)
for f in [701,980,1000,1016,1042,1065]:
 at(f);o=sel('银发 · 11 主体');print(f,np.round(np.array(o.matrix_world)[:3,:],3).tolist(),P(o).min(0),P(o).max(0))
at(701);o=sel('银发 · 11 主体')
k=o.data.shape_keys;print([(a.name,round(a.value,3))for a in k.key_blocks]);print(list(o.vertex_groups.keys()))
print(o.data.attributes.keys(),o.data.uv_layers.keys(),o.modifiers[0].levels)
x=np.array([v.co[:]for v in o.data.vertices]);z=x.copy()
for t in k.key_blocks[1:]:
 z+=(np.array([v.co[:]for v in t.data])-x)*t.value
w=np.array(o.matrix_world);Q=(z@w[:3,:3].T+w[:3,3])*1000
np.savez(v/'hair.npz',P=Q,E=np.array([e.vertices[:] for e in o.data.edges]),T=np.array([e.vertices[:]for e in o.data.loop_triangles]),M=w)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/'base.blend'),compress=True,relative_remap=False)
