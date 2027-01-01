from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
label=args[0];source=v/(args[1]+'.blend')
s=load(source);at(701)
O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones
names=['阔口袖筒.L','阔口袖筒.R','连肩长袖.L','连肩长袖.R','钴蓝','挂颈内裙','侧裙','下摆铆钉','白色内袖.L','白色内袖.R','蓝缎','肩部翻领','左叶','右叶']
obj=[sel('31 · '+n) for n in names]+[sel(n) for n in ['手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','38 · 座垫','银发 · 11 主体','S_actor_endminf_face','银发 · 11 额角','31 · 立领','肩颈 · 挂领','31 · 皮鞋.L · 鞋底','31 · 皮鞋.R · 鞋底','35 · 肩缝','视频补件 · 白色三角肩章','31 · 肩袖吊扣.R']]
N=[o.name for o in obj];F=[tris(o)for o in obj];fl=[f.tolist()if len(f)<100000 else []for f in F]
joints=[n+'.'+h for n in ('Wrist','IK-Wrist','UpperArm','Forearm','Thigh','Shoulder','IK-Foot')for h in 'LR']+['FK-Spine','FK-Neck','FK-Head','FK-Chest','TORSO-Spine','Spine','Chest','Neck']
def snap(n):return np.round(np.array(B[n].head,dtype=float)*1000,4).tolist()
dg=bpy.context.evaluated_depsgraph_get()
def wtree(j,X):
 if j not in X:X[j]=P(obj[j])
 if not fl[j]:fl[j]=F[j].tolist()
 return BVHTree.FromPolygons(X[j].tolist(),fl[j],all_triangles=True)
test=[(i,j)for i in (0,1,2,3,14,15,16,17,18,19) for j in (4,5,6,7)]+[(i,j)for i in (0,1,14,15)for j in (12,13,10)]+[(0,1),(14,15),(14,1),(15,0),(10,4),(8,2),(9,3)]+[(i,20)for i in [4,5,6,7,16,17]]
def cast(i,j,tree,X):
 if not i in tree:tree[i]=wtree(i,X)
 if not j in tree:tree[j]=wtree(j,X)
 return tree[i].overlap(tree[j])
def bound(i,X):
 return X[i].min(0),X[i].max(0)
def direction(i,j,q,X,tree):
 # Approximate negative signed gap on the contacting patch, sampled in world millimetres.
 # Expand from cut faces, limited geodesic neighborhood excludes distant back surfaces.
 seed=np.unique(F[i][q])
 mask=np.zeros(len(X[i]),bool);mask[seed]=True
 for _ in range(2 if i in (14,15) else 1):
  mask[F[i][np.any(mask[F[i]],axis=1)].ravel()]=True
 vp=X[i][np.where(mask)[0]];vp=vp[::max(1,len(vp)//100)]
 near=[tree[j].find_nearest(x) for x in vp]
 proj=np.sum((vp-np.array([x[0] for x in near]))*np.array([x[1] for x in near]),axis=1)
 depth=np.maximum(-proj,0.)
 return round(float(max(depth)),3)
def step(f):
 s.frame_set(f)
 X={i:P(o)for i,o in enumerate(obj)if i not in (21,22,23,24,25)}
 T={};bounds={i:bound(i,X)for i in X};hits={};depth={}
 for i,j in test:
  a,b=bounds[i];c,d=bounds[j]
  if (b<c).any()or (d<a).any():continue
  vals=cast(i,j,T,X)
  if not vals:continue
  k=f'{i}-{j}';hits[k]=len(vals)
  if (i<=3 or i in [14,15,16,10])and j in (4,5,6,1,15):
   depth[k]=direction(i,j,np.array(vals)[:,0],X,T)
 # Unscaled relative trees, including actual high-resolution hair in all frames.
 q=obj[21];w=q.evaluated_get(dg).matrix_world.copy();inv=w.inverted()
 def tree_local(i):
  e=obj[i].evaluated_get(dg);A=np.array(inv@e.matrix_world)
  if np.abs(A-np.eye(4)).max()<3e-7:return BVHTree.FromObject(obj[i],dg)
  if not fl[i]:fl[i]=F[i].tolist()
  Y=(X[i]if i in X else P(obj[i]))*.001
  return BVHTree.FromPolygons((Y@np.array(inv)[:3,:3].T+np.array(inv)[:3,3]).tolist(),fl[i],all_triangles=True)
 if 'quick' not in args:
  H=BVHTree.FromObject(q,dg)
  for i in (0,1,2,3,11,22,23,24,25,14,15):
   if i in (0,1,14,15) and bounds[i][1][2]<B['FK-Head'].head.z*1000-255:continue
   hit=H.overlap(tree_local(i))
   if hit:hits[f'21-{i}']=len(hit)
  if f<810 or f in [844,915,920,944,1000,1065,1192]:
   H=tree_local(22)
   for i in (0,1,2,3,11,14,15):
    if bounds[i][1][2]<B['FK-Head'].head.z*1000-160:continue
    hit=H.overlap(tree_local(i))
    if hit:hits[f'22-{i}']=len(hit)
 # Palm-to-lap distance: distal fingers/hand only. Arm is included only in intersections.
 dist=[]
 for i in (14,15):
  if 892<=f<=1085:
   points=X[i][np.linalg.norm(X[i]-np.array(snap('Wrist.'+'LR'[i-14])),axis=1)<159][::32]
   for j in [4,5,6]:
    if j not in T:T[j]=wtree(j,X)
   dist.append(round(min(T[j].find_nearest(q)[3]for q in points for j in [4,5,6]),3))
 rigid=[]
 for i in (29,30):
  u=rest[i]-rest[i].mean(0);w=X[i]-X[i].mean(0);a,y,c=np.linalg.svd(u.astype(float).T@w)
  rigid.append(round(float(np.linalg.norm(u@a@c-w,axis=1).max()),4))
 return {'j':[snap(n)for n in joints],'pairs':hits,'contact_depth_mm':depth,'lapgap':dist,'seam':float(np.linalg.norm(X[28][148]-X[28][153])),'rigid':rigid,'sticky':[float(B['Properties_Character_Human']['ShoulderSticky.'+h])for h in 'LR']},[X[26],X[27]]
D={'tag':label,'names':N,'channels':joints,'samePMX':digest(s)==json.loads((v/'v38accept.json').read_text())['sha']['v38'],'armatures':{o.name:len(o.data.bones) for o in O if o.type=='ARMATURE'},'modifiers':sum(any(m.type=='ARMATURE'and m.show_viewport and m.show_render for m in o.modifiers)for o in O if o.name.startswith('31 · ')),'frames':{}}
at(1);rest={i:P(obj[i])for i in (29,30)}
shoe=[];times=list(range(701,1277)) if len(args)<3 or args[2]in ('all','quick')else [int(t)for t in args[2].split(',')]
for f in times:
 d,x=step(f);D['frames'][f]=d;shoe.append(x)
 if f%25==0 or f in [701,740,750,844,915,920,944,1000,1065,1192]:
  print('CHECK',label,f,d['pairs'],flush=True);save('audit'+label,D)
np.savez_compressed(v/('ground'+label+'.npz'),L=np.stack([x[0]for x in shoe]),R=np.stack([x[1]for x in shoe]))
save('audit'+label,D);print('done',label,len(D['frames']),D['samePMX'],D['modifiers']);bpy.ops.file.report_missing_files()
