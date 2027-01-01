"""Analytic pose features. x to anatomical left, -y forward, z up in rest space."""
from .skin import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from functools import lru_cache
def dot(a,b):return (a*b).sum(-1)
def length(a):return np.sqrt(np.maximum(1e-18,dot(a,a)))
def unit(a):return a/length(a)[...,None]
def ease(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def blur(x,s=.68):return gaussian_filter1d(x,s,axis=0,mode='nearest')
def limit(d,l):return d*np.minimum(1.,l/length(d))[...,None]
def angle(a,b):return np.arccos(np.clip(dot(unit(a),unit(b)),-1.,1.))
def weight(p,q,r,n=22):
 d,i=cKDTree(q).query(p,k=min(n,len(q)))
 w=np.exp(-.5*(d/r)**2);w/=np.maximum(1e-70,w.sum(1,keepdims=True))
 return csr_matrix((w.ravel(),(np.arange(len(p)).repeat(w.shape[1]),i.ravel())),(len(p),len(q)))
def apply(W,d):return (W@d.transpose(1,0,2).reshape(d.shape[1],-1)).reshape(-1,len(d),3).transpose(1,0,2)
def measure(r,b,raw,fps):
 localR=r[:,1].transpose(0,2,1)[:,None]@r
 j=(b-b[:,1:2])@r[:,1]+bind[1]
 def loc(p):return (p-b[:,1:2])@r[:,1]+bind[1]
 L={k:loc(v)for k,v in raw.items()}
 chest=(b-b[:,3:4])@r[:,3]+bind[3]
 features=dict(pelvis_R=r[:,1],trunk_R=localR[:,3],trunk_bend=np.arctan2(-localR[:,3,1,2],localR[:,3,2,2]),trunk_yaw=np.arctan2(localR[:,3,1,0],localR[:,3,0,0]),relative_velocity=np.gradient(j,axis=0)*fps)
 caps=[]
 def cap(a,c,radius):caps.append(np.column_stack((a,c,np.full(len(a),radius))))
 def offset(i,v):return b[:,i]+r[:,i]@v
 cap(offset(5,[0,-.01,.024]),offset(5,[0,-.01,.116]),.104)
 cap(offset(3,[-.05,-.01,.026]),offset(3,[.05,-.01,.026]),.087)
 cap(b[:,2],offset(2,[0.,0.,.06]),.086)
 cap(offset(1,[-.056,.013,-.026]),offset(1,[.056,.013,-.026]),.089)
 for side,z in [(1,'L'),(-1,'R')]:
  a=37 if side==1 else 64;h=101 if side==1 else 109
  A=chest[:,a+2]-chest[:,a];D=j[:,h+2]-j[:,h]
  features['elevation'+z]=angle(A,np.array([0,0,-1]))
  features['forward'+z]=np.arctan2(-A[:,1],-A[:,2])
  features['abduct'+z]=np.arcsin(np.clip(side*unit(A)[:,0],-1,1))
  features['elbow'+z]=angle(A,chest[:,a+4]-chest[:,a+2])
  features['wrist'+z]=chest[:,a+4];features['wrist_R'+z]=r[:,3].transpose(0,2,1)@r[:,a+4]
  features['hip'+z]=np.arctan2(-D[:,1],-D[:,2])
  features['spread'+z]=np.arcsin(np.clip(side*unit(D)[:,0],-1,1))
  features['knee'+z]=angle(D,j[:,h+4]-j[:,h+2])
  cap(b[:,a],b[:,a+2],.039);cap(b[:,a+2],b[:,a+4],.031)
  cap(b[:,a+4],b[:,a+8],.034);cap(b[:,a+8],b[:,a+10],.023)
  cap(b[:,h],b[:,h+2],.074);cap(b[:,h+2],b[:,h+4],.046)
  features['hand_gap'+z]=np.array([cKDTree(x).query(y)[0].min() for x,y in zip(np.concatenate([L[k][:,::3] for k in (940,944,946,948,949)],1),L[848 if side==1 else 844][:,::19])])
 return j,L,features,np.stack(caps,axis=1).astype('<f4')
def form(j,L,m):
 # Short, compliant hem: continuous bend across front and side panels, not a uniform radius change.
 D={k:np.zeros_like(L[k]) for k in L if k not in (538,539,844,848,849,850)}
 for k in [940,944,946]:
  p=xyz[sel(k)];x,y,z=p.T
  left=ease(x,-.092,.092);front=ease(y,.043,-.097);back=ease(y,-.036,.087)
  bend=ease(z,1.023,.775)
  def mix(q):return q[0][:,None]*left+q[1][:,None]*(1-left)
  a=mix([m['hipL'],m['hipR']])
  spread=mix([m['spreadL'],m['spreadR']])
  # Positive hip flexion moves the front panel along the thigh and then upwards.
  theta=(np.maximum(a,0)*front+np.minimum(a,0)*back)*(.49+.22*ease(abs(a),.8,1.45))*bend
  zz=z-.898;yy=y+.008
  target=np.empty_like(L[k])
  target[:,:,0]=x+np.sign(x)*ease(abs(x),.043,.173)*np.clip(spread,-.07,.42)*.133*bend
  target[:,:,1]=np.cos(theta)*yy+np.sin(theta)*zz-.008
  target[:,:,2]=-np.sin(theta)*yy+np.cos(theta)*zz+.898
  # Preserve overlap by moving corresponding layers with the same continuous field.
  D[k]=(target-L[k])*ease(z,1.031,.916)[None,:,None]
 for side,z,k,c,i in [(1,'L',938,941,37),(-1,'R',939,942,64)]:
  P=L[k];p=xyz[sel(k)];a=j[:,i:i+1];e=j[:,i+2:i+3];wrist=j[:,i+4:i+5]
  line=unit(e-a);el=unit(wrist-e)
  v=P-a;radial=v-line*dot(v,line)[...,None]
  eh=ease(m['elevation'+z],.24,1.65)[:,None]
  upper=ease(p[:,2],1.14,1.27)*ease(p[:,2],1.365,1.325)
  shoulder=(.004+.009*eh)*upper*ease(length(radial),.009,.039)
  armpit=ease(p[:,0]*side,.189,.112)*ease(p[:,2],1.32,1.249)*ease(p[:,2],1.195,1.233)
  D[k]+=unit(radial)*shoulder[...,None]+line*((.007+.008*eh)*armpit)[...,None]
  flex=ease(m['elbow'+z],.36,2.16)[:,None]
  region=np.exp(-.5*(length(p-bind[i+2])/.082)**2)
  crease=unit(el-line);d=dot(P-e,crease)
  D[k]-=crease*(flex*region*(.003+.009*ease(d,-.02,.042)))[...,None]
 # Local drape inertia under chest motion. Fixed root, eased tip, filtered relative acceleration.
 dv=np.gradient(m['relative_velocity'][:,3],axis=0)*24
 sag=blur(m['trunk_bend'],.92)
 for k in [948,949,950]:
  p=xyz[sel(k)]
  tip=ease(p[:,2],p[:,2].max()-.018,p[:,2].min())
  lag=limit(-blur(dv,1.35)*.0013,.008);lag[:,1]-=np.clip(sag*.026,-.006,.022)
  D[k]=lag[:,None]*tip[None,:,None]
 return D
