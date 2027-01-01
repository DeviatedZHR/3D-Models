import sys,bpy,json,math,numpy as np,runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
v=p.parents[1]/'v385'
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(v/'B.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
s.frame_set(740)
b=B['Properties_Character_Human']
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def xyz(z):return [round(x,1)for x in np.array(z)*1000]
gain=json.loads((p/'track.json').read_text())['L']['keyed']
def at(f):
 b['ShoulderSticky.L']=gain.get(str(f),1.)
 r.update_tag();s.frame_set(f)
at(701)
names=['35 · 肩缝','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 钴蓝','31 · 肩部翻领','视频补件 · 白色三角肩章']
M=[sel(n)for n in names]
edges=[np.array([e.vertices[:]for e in o.data.edges])for o in M]
Q=[P(o)for o in M]
def leng(X,E):return np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)
at(750)
for o,Z,E in zip(M,Q,edges):
 X=P(o);a=leng(Z,E);c=leng(X,E)
 print(o.name,len(o.data.vertices),len(X),[m.type for m in o.modifiers],[(m.name,m.use_deform_preserve_volume)for m in o.modifiers if m.type=='ARMATURE'])
 print('keys:',[k.name for k in o.data.shape_keys.key_blocks][:6] if o.data.shape_keys else [])
 for i in np.argsort(-np.maximum(0.,c-a))[:4]:
  print(i,E[i],Z[E[i]].round(2).tolist(),X[E[i]].round(2).tolist(),round(float(a[i]),1),round(float(c[i]),1))
print('arm',[(n,xyz(B[n].head))for n in ['UpperArm.L','DEF-UpperArm_1.L']])
