import bpy,numpy as np,math,json,sys,time,runpy
from pathlib import Path
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]

runpy.run_path(str(path/"adapt.py"))["apply"](s,fit=True)
ctrl=s.objects["38.5 · 服装屈髋映射"]
O=g
ts=[1,900,904,907,910,911,912,913,914,915,916,917,918,919,920,922,924,926,928,930,932,935,940,944,950,963,978,991,1000,1010,1020,1030,1040,1045,1049,1050,1053,1055,1057,1059,1060,1061,1062,1063,1064,1065,1066,1068,1070,1075]
G=O[:4]
K=[o.shape_key_add(name='J',from_mix=False)for o in G]
V=[]
for o,k in zip(G,K):
 A=np.empty((len(k.data),3),'f');k.data.foreach_get('co',A.ravel());V.append(A)
for j in range(4):
 for o,k,base in zip(G,K,V):
  k.data.foreach_set('co',np.ascontiguousarray(base+([0.,0.,0.] if j==0 else .001*np.eye(3)[j-1]),'f').ravel())
  k.value=1
  o.data.shape_keys.update_tag();o.data.update()
 bpy.context.view_layer.update()
 for t in ts:
  s.frame_set(t);X=[P(o)for o in G]
  parm={f'a{i}':x for i,x in enumerate(X)}
  if j==0:
   for n in ['Thigh.L','Thigh.R','FK-Spine','TORSO-Spine','Knee.L','Knee.R']:
    parm[n]=np.array(B[n].head)*1000;parm[n+'M']=np.array(B[n].matrix);parm[n+'q']=np.array(B[n].rotation_quaternion)
   parm['input']=np.array([ctrl['eL'],ctrl['eR'],ctrl['depth'],B['TORSO-Spine'].rotation_quaternion.x,B['FK-Spine'].rotation_quaternion.x])
  np.savez(path/f'j{j}_{t}.npz',**parm)
 print('done',j,flush=True)
