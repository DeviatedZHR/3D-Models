"""BVH in world mm. Estimate visible length using actual triangle cut segments with 3 depth directions. Not a label of every visible defect."""
from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
label=args[0]
s=load(v/(args[1]+'.blend'));at(1)
cl=['阔口袖筒.L','阔口袖筒.R','连肩长袖.L','连肩长袖.R','白色内袖.L','白色内袖.R','钴蓝','挂颈内裙','侧裙','左叶','右叶','蓝缎','袖箍与星扣.L','袖箍与星扣.R','下摆铆钉']
obj=[sel('31 · '+n) for n in cl]+[sel(i)for i in ['手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 肩部翻领','31 · 及膝袜.L','31 · 及膝袜.R','31 · 银星胸','31 · 斜襟','31 · 侧腰','38 · 座垫','31 · 立领','肩颈 · 挂领','35 · 肩缝','31 · 肩袖吊扣.R','视频补件 · 白色三角肩章']]
B=s.objects['RIG_FEMEND'].pose.bones
joints=[n+'.'+h for n in ('Wrist','IK-Wrist','UpperArm','Forearm','Thigh','Shoulder','IK-Foot')for h in 'LR']+['FK-Spine','FK-Neck','FK-Head','FK-Chest','TORSO-Spine','Spine','Chest','Neck']
def snap(n):return np.round(np.array(B[n].head,dtype=float)*1000,4).tolist()
F=[tris(o)for o in obj];fl=[f.tolist() for f in F];N=np.cumsum([0]+[len(P(o))for o in obj]);allF=np.vstack([f+i for i,f in zip(N,F)]).tolist()
# Assign anatomical regions on the neutral, subdivided mesh by distance along the wrist-to-MCP direction.
zones=[]
for h,l in enumerate('LR'):
 x=P(obj[15+h]);w=np.array(snap('Wrist.'+l));el=np.array(snap('Forearm.'+l))
 metacarpals=[n for n in B.keys()if ('F_Index' in n or 'Index' in n)and n.endswith('.'+l)]
 ax=(w-el)/np.linalg.norm(w-el)
 far=x[np.linalg.norm(x-w,axis=1)<189];a=far[(far-w)@ax>30].mean(0)-w
 if (not np.isfinite(a).all()) or np.linalg.norm(a)<1:a=ax
 u=(x-w)@(a/np.linalg.norm(a))
 zones.append(np.digitize(u[F[15+h]].mean(1),[-5,28,73]))
def pairs(a,b):return [(i,j)for i in a for j in b]
panel=[6,7,8,14];lap=[17,18,20,21]
test={'LLeg':[(15,17)],'RLeg':[(16,17)],'LSafe':[(15,18)],'RSafe':[(16,18)],'palm':[(15,16)],'handCloth':pairs([15,16],panel),'cuff':pairs([0,1],panel),'long':pairs([2,3],panel),'neck':pairs([9,10,11],[15,16,0,1,2,3]),'liner':[(4,2),(5,3)],'legCloth':pairs(lap,panel),'bodySleeve':pairs(lap,[0,1,2,3,4,5]),'stool':pairs([25],lap+panel),'metal':pairs([12,13],panel+[9,10,11])+pairs([15,16,0,1,2,3],[22,23,24]),'tie':pairs([11],[6,7]),'under':pairs([15,16],[20,21]),'front':[(0,1),(15,1),(16,0)]}
dirs=np.array([[sin(d(z))*cos(d(4)),-cos(d(z))*cos(d(4)),sin(d(4))] for z in [0,90,-43]])
def hits(a,b):
 # segment-triangle intersection via Moller-Trumbore. Limit degenerate points to the measured triangles.
 p=a;u=a[:,[1,2,0]]-p;v0=b[:,:1]
 e=b[:,1:2]-v0;f=b[:,2:]-v0;h=np.cross(u,f);det=(e*h).sum(2)
 s=p-v0; q=np.cross(s,e); inv=1/np.where(abs(det)>1e-8,det,np.inf)
 x=inv*(s*h).sum(2);y=inv*(u*q).sum(2);t=inv*(f*q).sum(2)
 m=(abs(det)>1e-8)&(x>=-1e-5)&(y>=-1e-5)&(x+y<=1.00001)&(t>=-1.e-5)&(t<=1.00001)
 return np.where(m[:,:,None],p+u*t[:,:,None],np.nan)
def cuts(a,b):
 y=np.concatenate((hits(a,b),hits(b,a)),axis=1)
 w=np.isfinite(y[:,:,0]);ids=np.where(w.sum(1)>=2)[0];yy=y[ids];ww=w[ids]
 start=yy[np.arange(len(ids)),ww.argmax(1)]
 delta=np.nan_to_num(yy-start[:,None]);end=delta[np.arange(len(ids)),(delta*delta).sum(2).argmax(1)]
 return start+.5*end,np.sqrt((end*end).sum(1))
def unit(x):return x/max(1.e-9,np.linalg.norm(x))
def run(t):
 s.frame_set(t);X=[P(o)for o in obj];bb=[(x.min(0),x.max(0))for x in X]
 def get(i):
  if i not in tr:tr[i]=BVHTree.FromPolygons(X[i].tolist(),fl[i],all_triangles=True)
  return tr[i]
 tr={};cnt={};vis={};reg={};depth={};exam={}
 for k,pairs0 in test.items():
  cutsx=[];n=0
  for i,j in pairs0:
   if (bb[i][0]>bb[j][1]).any()or (bb[j][0]>bb[i][1]).any():continue
   h=get(i).overlap(get(j))
   if not h:continue
   n+=len(h);u,w=np.array(h).T;exam['%d-%d'%(i,j)]=len(h)
   if i in (15,16) and j in (17,18,6,7,8,14,16):
    z=np.bincount(zones[i-15][u],minlength=4);reg[k]=(np.array(reg.get(k,[0]*4))+z).tolist()
   if k in ('LLeg','RLeg','LSafe','RSafe','palm','cuff','handCloth','long','legCloth','bodySleeve'):
    seed=np.unique(F[i][u]);mask=np.zeros(len(X[i]),bool);mask[seed]=True
    if k in ('LLeg','RLeg','LSafe','RSafe','palm'):
     for _ in range(5):mask[F[i][mask[F[i]].any(1)].ravel()]=True
    x=X[i][mask];x=x[::max(len(x)//160,1)]
    near=[tr[j].find_nearest(q) for q in x]
    dep=-(x-np.array([q[0]for q in near]))*np.array([q[1]for q in near])
    depth[k]=max(depth.get(k,0.),round(float(dep.sum(1).max()),3))
   if k in ('cuff','long','handCloth','neck','metal','bodySleeve','legCloth','palm','tie','liner'):
    cutsx.append((i,j,u,w))
  cnt[k]=n
  if cutsx:vis[k]=cutsx
 V={}
 if vis:
  depthTest=BVHTree.FromPolygons(np.concatenate(X).tolist(),allF,all_triangles=True)
  for k,h in vis.items():
   a=np.vstack([X[i][F[i][u]]for i,j,u,w in h]);b=np.vstack([X[j][F[j][w]]for i,j,u,w in h])
   mid,length=cuts(a,b)
   if len(mid)==0:continue
   # one ray per occupied 2 mm cell, integration by segment length
   _,first,rev=np.unique((mid*.5).round().astype(int),axis=0,return_index=True,return_inverse=True)
   wt=np.bincount(rev.ravel(),length);samples=mid[first]
   V[k]=[round(float(sum(w for p,w in zip((samples+.7*dr).tolist(),wt) if depthTest.ray_cast(p,dr,1850.)[0]is None)),2)for dr in dirs]
 rigid=[]
 for i in (12,13,29,30):
  a=X[i]-X[i].mean(0);x=ref[i];u,z,vh=np.linalg.svd(x.T@a);rigid.append(round(np.linalg.norm(x@u@vh-a,axis=1).max(),4))
 return dict(pairs=cnt,detail=exam,zone=reg,depth=depth,visible=V,rigid=rigid,J=[snap(n)for n in joints],seam=round(np.linalg.norm(X[28][148]-X[28][153]),4))
ref={i:P(obj[i])-P(obj[i]).mean(0)for i in (12,13,29,30)}
report=dict(names=[o.name for o in obj],channels=joints,frames={},digest=digest(s))
for t in (list(range(701,1277)) if len(args)==2 else list(map(int,args[2:]))):
 report['frames'][t]=run(t)
 if t%32==0 or t in [701,750,915,1000,1065,1085,1192]:print('check',t,report['frames'][t]['pairs'],flush=True);save('check'+label,report)
save('check'+label,report);print('DONE',label,len(report['frames']),flush=True)

