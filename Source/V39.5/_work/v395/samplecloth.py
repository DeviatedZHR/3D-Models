from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
vsrc=args[0];out=args[1];s=load(v/(vsrc+'.blend'));at(1);R=s.objects['RIG_FEMEND'];B=R.pose.bones
names=['阔口袖筒','连肩长袖','白色内袖','袖箍与星扣']
O=[sel('31 · '+n+'.'+h) for h in 'LR' for n in names]+[sel('31 · '+n) for n in ('钴蓝','挂颈内裙','侧裙','下摆铆钉')]+[sel('手掌与前臂.'+h) for h in 'LR']+[sel('双腿 ·'),sel('31 · 肩部翻领')]
N=np.cumsum([0]+[len(P(o))for o in O])
def bone(n):return np.array(R.matrix_world@B[n].matrix)
def pose():
 return np.array([bone(n+'.'+h) for h in 'LR' for n in ['V36-Rigid-Forearm_2','Wrist','Forearm','UpperArm','Thigh']]+[bone('Spine'),bone('Chest')])
t=list(range(701,1277))if args[2]=='all'else [int(x)for x in args[2].split(',')]
def invlist():
 return np.array([np.linalg.inv(np.array(o.matrix_world)[:3,:3]) for o in O[:12]])
M=invlist()
X=[];J=[];F={str(i):tris(o) for i,o in enumerate(O[:12])};norm=[o.name for o in O]
for f in [1]+t:
 s.frame_set(f)
 U=np.vstack([P(o)for o in O]);X.append(np.concatenate([U[:N[12]],U[N[12]:N[13]:16],U[N[13]:N[14]:16],U[N[14]:]]).astype("f"));J.append(pose())
 if f==1:
  print('vert',N,flush=True)
  for i in range(4):
   Y=U[N[i]:N[i+1]];w=J[-1][1,:3,3]*1000;a=w-J[-1][2,:3,3]*1000;a/=np.linalg.norm(a);r=Y-w;z=r@a;r-=z[:,None]*a
   print(O[i].name,np.round(np.percentile(z,[0,10,50,90,100]),1),np.round(np.percentile(np.linalg.norm(r,axis=1),[0,10,50,90,100]),1),len(Y),[g.name for g in O[i].vertex_groups][:16],flush=True)
 if f%100==0:print(f,flush=True)
N[13:]-=N[13]-N[12]-len(U[N[12]:N[13]:16])
N[14:]-=N[14]-N[13]-(N[13]-N[12])
np.savez(v/(out+'.npz'),X=X,M=M,J=J,N=N,T=t,names=norm,**F)
