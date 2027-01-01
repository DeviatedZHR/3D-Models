import bpy,numpy as np,math,json,sys,time,runpy
from pathlib import Path
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve() if args else path.parents[1]/'v39/base.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]

from mathutils.bvhtree import BVHTree
if (path.parent/'spans.json').is_file():
 spans=json.loads((path.parent/'spans.json').read_text('utf8'))
else:spans={'walk':(776,818),'sit':(918,941),'rise':(955,971)}
tag=args[1]if len(args)>1 else 'test'
if tag not in ('raw','done','composed'):print('ADAPT',runpy.run_path(str(path/'adapt.py'))['apply'](s))
ctrl=s.objects.get('38.5 · 服装屈髋映射')
other=[sel(n)for n in ['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','38 · 座垫','31 · 蓝缎飘带']]
O=g+other
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
F=[np.asarray([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O];F0=[f.tolist()for f in F];dg=None
rest=[P(o)for o in O]
for o in s.objects:
 if o.name.startswith('38 ·')and o.type=='MESH':print(o.name, np.round(P(o).min(0),1),np.round(P(o).max(0),1),str(o.parent)[:25],str(o.constraints)[:30])

print('objects',[(o.name,len(r))for o,r in zip(O,rest)],flush=True)
print('mounted', [k.name for k in O[13].data.shape_keys.key_blocks],dict(ctrl.items()),flush=True)
pks=[(i,j)for i in range(4)for j in range(4,13)]+[(13,2),(4,12),(5,12)]
def scan(t):
 s.frame_set(t)
 
 D=bpy.context.evaluated_depsgraph_get()
 X=[P(o)for o in O]
 trees=[]
 for j,o in enumerate(O):
  W=np.array(o.evaluated_get(D).matrix_world)
  if j in (8,9,10,11) and np.max(np.abs(W-np.eye(4)))<.0000003:tree=BVHTree.FromObject(o,D)
  else:tree=BVHTree.FromPolygons((X[j]*.001).tolist(),F0[j],all_triangles=True)
  trees.append(tree)
 a={}
 for i,j in pks:
  pairs=trees[i].overlap(trees[j])
  if not pairs:continue
  idx=np.unique(F[i][np.array(pairs)[:,0]])
  a[f'{i}-{j}']=[len(pairs),[np.round(h,1).tolist()for h in [rest[i][idx].min(0),rest[i][idx].max(0),X[i][idx].mean(0)]]]
 uv=[-B['TORSO-Spine'].location.y]+([float(ctrl[x])for x in ('eL','eR','predict','depth')] if ctrl else [])
 rr=dict(measures=uv,hits=a,wrists=np.round(np.array([B['IK-Wrist.'+side].head for side in 'LR'])*1000,1).tolist(),seat_delta_z=float(np.min(X[5][:,2])-464))
 if False and 915<=t<=1050 and t%6==0:
  vals=[]
  for j in [10,11,8,9]:
   # Measure closest point between each relaxed hand and garment, including thigh.
   Q=X[j];ix=np.where(abs(rest[j][:,0])>417)[0][::32] if j>9 else np.arange(len(Q))
   best=(999.,None,None,None)
   for k in [0,1,2,4]:
    tr=trees[k]
    sample=[tr.find_nearest(v)for v in Q[ix]*.001]
    dd=np.array([z[3] for z in sample]);i=np.argmin(dd)
    if dd[i]*1000<best[0]:best=(round(float(dd[i]*1000),2),k,np.round(Q[ix[i]],2).tolist(),np.round(np.array(sample[i][0])*1000,2).tolist())
   vals.append(best)
  rr['hands']=vals; print('clearance',t,[x[0]for x in vals],flush=True)
 print(t,np.round(uv,3),np.round([[p*1000 for p in B[n].head]for n in ['Thigh.L','Knee.L','IK-Foot.L']]).astype(int).ravel().tolist(),'pelvis',round(X[5][:,2].min(),1),round(X[0][:,2].min(),1),{k:v[0]for k,v in a.items()},flush=True)
 return rr
K=[('0-%d'%i)for i in range(4,13)]+['1-4','2-4']
pks=[(i,j)for i in range(4)for j in [4,5,6,7,12]]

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
   for i in range(4,8):parm[f'a{i}']=P(O[i])
   for n in ['Thigh.L','Thigh.R','FK-Spine','TORSO-Spine','Knee.L','Knee.R']:
    parm[n]=np.array(B[n].head)*1000;parm[n+'M']=np.array(B[n].matrix);parm[n+'q']=np.array(B[n].rotation_quaternion)
   parm['input']=np.array([ctrl['eL'],ctrl['eR'],ctrl['depth'],B['TORSO-Spine'].rotation_quaternion.x,B['FK-Spine'].rotation_quaternion.x])
   parm['F4']=F[4];parm['F5']=F[5]
  np.savez(path/f'j{j}_{t}.npz',**parm)
 print('done',j,flush=True)
