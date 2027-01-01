import bpy,sys,json,time,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent; r=p.parents[1]; A=json.loads((p/'survey.json').read_text('utf8'))
file=next(r.glob('*-V39.6-*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False,load_ui=False)
s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
R=s.objects['RIG_FEMEND'];names=[o.name for o in R.pose.bones]
ctrl=s.objects['37 · 表情与视线']
sk=[10,12,422,423]
def src(i):return s.objects[A[i]['n']]
ids=[i for i,o in enumerate(A) if not o['hide']and o['t'] and i<971 and (i<612 or i>=844 or i in (727,728)or o['type']=='MESH' or o['n'].startswith(('尾翼','流光')))]
def ww(i,o):
 if i in sk or i==9:return 'DEF-Head'
 if o.parent_bone:return o.parent_bone
 return ''
for i in ids:
 o=src(i)
 if o.type=='CURVE':
  o.data.bevel_resolution=0;o.data.resolution_u=2
  for k in o.data.splines:k.resolution_u=2
 for m in o.modifiers:
  if m.type=='SUBSURF' and i!=10 and i!=12:m.levels=min(m.levels,1 if i in (559,844,848,849)else 0)
  if m.type=='SOLIDIFY' and 612<=i<=850:m.show_viewport=False
  if m.type=='BEVEL':m.segments=1
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
bones=set()
for i in ids:
 o=src(i)
 if ww(i,o):bones.add(ww(i,o))
 else:bones.update(g for g in A[i]['groups'] if g in names and R.data.bones[g].use_deform)
print('missing',bones-set(names),flush=True)
bones=(bones&set(names))|{n for n in names if n in ['DEF-Spine','DEF-Chest','DEF-Head','DEF-Neck','DEF-Foot.L','DEF-Foot.R','DEF-Toes.L','DEF-Toes.R','DEF-Hips','DEF-Pelvis','DEF-Root','DEF-Shoulder.L','DEF-Shoulder.R']}
bn=sorted(bones);bi={k:i for i,k in enumerate(bn)}
def pose():
 return np.array([np.array(R.matrix_world@R.pose.bones[n].matrix)for n in bn])
rest=pose();print('bones',bn,flush=True)
rec={};buf={};total=0;W={}
def get(o,m):
 x=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',x);w=np.asarray(o.matrix_world,dtype='f');return (x.reshape(-1,3)@w[:3,:3].T+w[:3,3])
for i in ids:
 o=src(i);e=o.evaluated_get(dg);m=e.to_mesh();X=get(e,m);total+=len(m.loop_triangles)
 bone=ww(i,o)
 wi=np.zeros((len(X),4),'i');wt=np.zeros((len(X),4),'f');un=0;ex=0;mx=0
 if bone:wi[:,0]=bi[bone];wt[:,0]=1
 else:
  for k,u in enumerate(m.vertices):
   points=sorted([(g.weight,bi[o.vertex_groups[g.group].name]) for g in u.groups if g.weight>1.e-6 and o.vertex_groups[g.group].name in bi],reverse=True);mx=max(mx,len(points));ex+=int(len(points)>4)
   if not points:points=[(1.,bi['DEF-Chest'])];un+=1
   for j,(v,n)in enumerate(points[:4]):wi[k,j]=n;wt[k,j]=v
  wt/=wt.sum(1,keepdims=True)
 rec[i]=[len(X),len(m.loop_triangles),bone,un,ex,mx];W['w'+str(i)]=wt;W['i'+str(i)]=wi;W['x'+str(i)]=X
 if i in (538,539):W['hair'+str(i)]=np.array([[next((g.weight for g in u.groups if g.group==v.index),0)for v in o.vertex_groups]for u in m.vertices],'f')
 if (not bone or i in sk or i==538)and i not in (953,954,957,958,952,961,962,963,964,0):buf[i]=np.lib.format.open_memmap(p/('s%d.npy'%i),'w+',dtype='f',shape=(576,len(X),3))
 e.to_mesh_clear()
(p/'rec.json').write_text(json.dumps(rec),'utf8')
np.savez(p/'rest.npz',bones=bn,mat=rest,length=[R.pose.bones[n].length for n in bn],**W)
print('total',total,'animated',list(buf),'ctrl',list(ctrl.items())[:18],flush=True)
print('all DEF',[(n,R.pose.bones[n].parent.name if R.pose.bones[n].parent else None)for n in bn],flush=True)
print('scale',[(n,np.round(np.linalg.norm(u[:3,:3],axis=0),3)) for n,u in zip(bn,rest) if np.max(np.abs(np.linalg.norm(u[:3,:3],axis=0)-1))>.01][:8],flush=True)
controls=['gazeX','gazeY','blink','smile','joy','surprise','puzzled','focus','aa','ee','oh']
data={};t0=time.time()
for t in range(576):
 s.frame_set(701+t)
 for i,b in buf.items():
  e=src(i).evaluated_get(dg);b[t]=get(e,e.data)
 data[t]=(pose(),[ctrl[k]for k in controls])
 if t%60==0:print('sampling',t,time.time()-t0,flush=True)
for b in buf.values():b.flush()
np.savez(p/'motion.npz',mat=np.stack([x for x,y in data.values()]),ctrl=controls,val=np.stack([y for x,y in data.values()]))
s.frame_set(1);ctrl.animation_data_clear()
U={}
for name in ['Base']+controls+['left','down','half','closedJoy']:
 for k in controls:ctrl[k]=float(k==name or name=='closedJoy' and k in ['blink','joy'])
 if name=='left':ctrl['gazeX']=-1.
 if name=='down':ctrl['gazeY']=-1.
 if name=='half':ctrl['blink']=.5
 ctrl.update_tag();s.frame_set(1);bpy.context.view_layer.update()
 for i in sk:
  e=src(i).evaluated_get(dg);U[str(i)+name]=get(e,e.data)
np.savez(p/'face.npz',**U);print('done',time.time()-t0)
