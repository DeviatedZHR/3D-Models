"""Rest-relative three-node strand solver. Units m,kg,s, acceleration sampled from Blender. Python + NumPy + SciPy."""
from pathlib import Path
import numpy as np, json,os,runpy
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
p=Path(__file__).resolve().parent
def norm(x):return np.linalg.norm(x,axis=-1,keepdims=True)
def unit(x):return x/np.maximum(1e-8,norm(x))
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def bound(x,a):return x*np.minimum(1.,a/(norm(x)+1e-10))
def V(A,B,C):return np.cross(B-A,C-A)
def solve(env):
 a=np.load(p/'motion.npz');P=a['P'].astype('d');E=a['E'];T=a['T'];n=len(P);Y=a['Y'];F=a['F']
 z=1545.;ii=E[(P[E,2]<z).all(1)]
 k=connected_components(coo_matrix((np.ones(len(ii)),tuple(ii.T)),shape=(n,n)),directed=False)[1]
 idx,cnt=np.unique(k,return_counts=True)
 fd=cKDTree(F).query(P)[0];ld=cKDTree(Y).query(P)[0]
 params=json.loads((p/'hair.json').read_text(encoding='utf8'))
 S=[];dc=np.zeros_like(P)
 for c in idx[cnt>=16]:
  I=np.where(k==c)[0];u=P[I];tip=u[u[:,2].argmin()]
  x,y,h=tip;lo,hi=h,min(z,u[:,2].max())
  if hi-h<14:continue
  if len(I)>950:group='cape'
  elif abs(x)<76 and y<-50 and h>1490:group='fringe'
  elif y>55 and abs(x)<95:group='nape'
  elif y<-40 and h<1455:group='cheek'
  elif len(I)<142 or abs(x)>114:group='wisp'
  else:group='left' if x>0 else 'right'
  b=hi-lo
  # Preserve the bridge over the cranium and ear. Width easing on separate narrow locks, never the cap.
  t=np.clip((hi-u[:,2])/b,0,1)
  ref=np.linspace(0,1,21)
  cs=np.exp(-((ref[:,None]-t[None,:])/.114)**2)
  mid=(cs@u)/np.maximum(cs.sum(1,keepdims=True),1.e-11)
  w=np.stack([np.interp(t,ref,j)for j in mid.T],1)
  if group in ('left','right','wisp','cheek','nape')and len(I)<650:
   curve=(.66*np.sin(np.pi*t)**2-.42*smooth((t-.45)/.55))*min(1,b/98)
   local=(w-u)*np.array([.13,.14,.0])*smooth((t[:,None]-.60)/.37)
   local[:,0]+=np.sign(x)*curve
   local[:,1]+=(.8 if y>0 else -.85)*np.sin(np.pi*t)**2 * min(1,b/102)
   dc[I]=bound(local,1.85)*smooth(t[:,None]/.27)*(.1+.90*smooth(fd[I,None]/11))*(.25+.75*smooth(ld[I,None]/12))
  if group=='fringe':
   dc[I]=bound((w-u)*np.array([.125,.08,0]),.6)*smooth((t[:,None]-.43)/.57)
  # A lock which starts below the cutoff can be attached lower than its neighbours.
  J=I[np.argmin(u[:,2])]
  S.append(dict(id=int(I[0]),I=I,t=t,group=group,tip=J,length=b))
 for step in range(14):
  n0=V(*P[T].transpose(1,0,2));nt=V(*(P+dc)[T].transpose(1,0,2))
  fx=(np.sum(unit(n0)*unit(nt),axis=1)<.87) | ((norm(nt)/(norm(n0)+1e-12)).ravel()<.79)
  fx&=norm(n0).ravel()>1e-5
  if not fx.any():break
  for ix in T[fx]:
   dc[ix]=dc[ix]*.44+dc[ix].mean(0)*.56
 P+=dc
 m=len(S);G=[];B=np.zeros((n,3*m));R=[];cfg=[];surf=[];percent=[]
 for j,r in enumerate(S):
  I,t,g=r['I'],r['t'],r['group']
  # Cubic Bernstein weights with a pinned zero displacement at the root.
  w=np.stack([3*t*(1-t)**2,3*t*t*(1-t),t**3],1)
  w*=smooth(t/.4)[:,None]
  if g in ('left','right','cheek','wisp'):w*=.52+.48*smooth(ld[I,None]/13)
  B[I,j*3:j*3+3]=w
  Q=P[I];a1=np.exp(-((t[None,:]-np.array([.33,.66,.966])[:,None])/.16)**2)
  R.append(a1@Q/a1.sum(1,keepdims=True))
  G.append(g)
  mass,hz,zeta,inertia,grav,area,rad,limit=params[g]
  variation=.93+.14*((r['id']*71+113)%251)/251
  kg=mass*.001
  kappa=kg*(hz*2*np.pi*variation)**2
  cfg.append([kg,kappa,2*zeta*np.sqrt(kappa*kg),inertia,grav,area*.0001,rad*.001,limit*.001])
  percent.append(float(np.percentile(fd[I],6)))
  r['info']={'id':r['id'],'tip':int(r['tip']),'points':int(len(I)),'group':g,'lengthZ_mm':round(float(r['length']),2),'stiffness_N_m':float(kappa)}
 # Local contact envelope of the inner hair lining. Smooth falloff, no change of topology.
 atten=smooth((ld-5.)/23.)
 # Relax along mesh only, keep zero near contact. The liner rides with the existing shoulder-lift corrective.
 for _ in range(4):
  D=np.bincount(E.ravel(),weights=atten[E[:,::-1]].ravel(),minlength=len(atten))
  atten=np.minimum(atten, .22*atten+.78*D/np.maximum(np.bincount(E.ravel(),minlength=len(atten)),1))
 B*=atten[:,None]
 dc*=atten[:,None]
 P=a['P'].astype('d')+dc
 root=np.array(R)*.001;cfg=np.array(cfg)
 mass,K,D,iner,grav,area,rad,limit=[q[:,None,None] for q in cfg.T]
 omega=K/mass*np.array([1.45,1.17,1.])[:,None]
 damp=D/mass*np.array([1.16,1.08,1.])[:,None]
 # True body clearance sampled from the face mesh and shoulder envelope, in head space.
 tangent=unit(np.gradient(root,axis=1));xy=unit((root-[0,.014,0])*[1,1,0])
 headroom=np.clip(np.array(percent)[:,None,None]*.001-.004,.00035,.027)
 frac=np.array([.24,.63,1.])[:,None]
 M=a['M'];N=len(M);fps=env['fps']
 path=np.einsum('nij,abj->nabi',M[:,:3,:3],root)+M[:,:3,3][:,None,None,:]
 dt=1/fps
 vel=np.gradient(path,axis=0)/dt;acc=np.gradient(vel,axis=0)/dt;vel[0]=0;acc[0]=0
 C=a['C']
 ranges=[];candidates=[]
 for i in range(N):
  pts=C[i];pts=pts[pts[:,2]>1330]
  near=cKDTree(pts).query(root.reshape(-1,3)*1000)
  direction=root-.001*pts[near[1]].reshape(root.shape)
  candidates.append((unit(direction),np.maximum(.0,norm(direction)-rad)))
 disp=np.zeros_like(root);speed=np.zeros_like(root);history=[];contacts=[]
 sub=8;d=dt/sub
 for i in range(N):
  f=env['start']+i
  mat=M[i,:3,:3]
  # Parallel transport the relative state into the new skull frame.
  if i>0:
   transport=M[i-1,:3,:3].T@mat
   speed=speed@transport;disp=disp@transport
  wind=np.asarray(env['wind'](f))
  normal,room=candidates[i]
  force=-iner*bound(acc[i]@mat,14.)+grav*(np.array([0,0,-9.81])*env.get('gravity',lambda f:1.)(f)@mat-np.array([0,0,-9.81]))
  rel=(wind-vel[i])@mat
  col=[0,0,0]
  for substep in range(sub if i else 0):
   airflow=rel-speed
   air=.43*1.225*area/mass*norm(airflow)*airflow
   ext=(force+air)*frac
   ext-=.87*np.sum(ext*tangent,axis=2,keepdims=True)*tangent
   along=np.concatenate([np.zeros_like(disp[:,:1]),disp[:,:2]],axis=1)
   spring=omega*(disp-along*.49)
   spring[:,:2]-=.11*spring[:,1:]
   speed+=d*(ext-spring-damp*speed)
   new=disp+d*speed
   # unilateral guards: face and scalp, shoulders, radial travel
   for a0,room0,nb in [(xy,headroom*frac,0),(normal,room,1)]:
    pen=np.minimum(0.,np.sum(new*a0,axis=2,keepdims=True)+room0)
    col[nb]+=int(np.count_nonzero(pen))
    new-=a0*pen
   col[2]+=int(np.count_nonzero(norm(new)>limit*frac))
   new=bound(new,limit*frac)
   speed=(new-disp)/d
   disp=new
  history.append(disp.copy());contacts.append(col)
 history=np.stack(history)*1000
 return history,B,P,S


env=runpy.run_path(str(p/'wind.py'))['config']()
env['wind']=lambda f:(0.,0.,0.)
u,b,_,groups=solve(env)
env['gravity']=lambda f: 0. if 1070<=f<=1102 else 1.
z,b,_,groups=solve(env)
tips=np.array([r['tip']for r in groups])
trace={}
for label,sim in [('wind',np.load(p/'guide.npz')['delta']),('windOff',u),('removeGandRestore',z)]:
 a=norm(b[tips][None]@sim.reshape(len(sim),-1,3)).reshape(len(sim),len(groups))
 trace[label]=a.max(1).tolist()
 print(label,{i:round(float(a[i-701].max()),4)for i in [1016,1018,1022,1036,1042,1044,1048,1066,1094,1102,1104,1109,1115,1125,1138,1160]},flush=True)
(p/'gravity_check.json').write_text(json.dumps(trace),'utf8')
