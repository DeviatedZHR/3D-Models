"""E3-C full take lift. Per-side phase from source kinematics, no action-dependent weights."""
from kin import *
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve,splu
from scipy.ndimage import maximum_filter1d,minimum_filter1d
from scipy.optimize import minimize
sys.path.insert(0,str(V/'Motion'))
import retarget as rt
def source(c):
 meta=json.loads((V/f'Motion/Controls/{c}.json').read_bytes())
 b=rt.Bvh(V/'Motion/sources'/meta['source'])
 assert b.sha==meta['sha256']
 return rt.source(b,rt.mapping(b),*meta['inclusive'],24)[0]
def phases(src,s,d0):
 # Both confidence and contact availability are required. Never force a loose hand onto the thigh.
 h,k,w,v=(src[u+'LR'[s]]*1000 for u in ['hip','knee','hand','index'])
 z=unit(k-h);u=src['hipL']-src['hipR'];y=unit(np.cross(z,u));x=unit(np.cross(y,z))
 local=mv(np.stack((x,y,z),1),(w+v)*.5-h)
 radius=norm(local[:,:2],axis=1)
 step=norm(np.diff(local,axis=0),axis=1);speed=gaussian_filter1d(np.r_[step[0],step],1.1)
 still=(radius<74)&(speed<4.2)
 viable=minimum_filter1d(d0,7)<1
 support=minimum_filter1d(still.astype(int),5).astype(bool)&viable
 near=maximum_filter1d(still.astype(int),19)>0
 slide=(~support)&near&(speed>3.)&(radius<112)&viable
 return radius,speed,support,slide,gaussian_filter1d(support.astype(float),1.65),gaussian_filter1d(slide.astype(float),1.25)
def blocks(x):
 x=np.asarray(x);n=len(x)
 return sp.bsr_matrix((x,np.arange(n),np.arange(n+1)),shape=(n*x.shape[1],n*x.shape[2])).tocsr()
def kron(d,k):return sp.kron(sp.csr_matrix(d),sp.eye(k),format='csr')
def setup(a,src):
 a.ph=phases(src,a.s,a.d0)
 a.sup=a.ph[-2];a.sld=a.ph[-1]
 a.D=kron(a.D1,3);a.DD=kron(a.D2,3);a.T=blocks(a.tan)
 a.I=sp.eye(a.n*7,format='csr')
def addsys(H,b):
 class System:
  def __init__(self):self.h=H;self.r=b
  def add(self,J,y,w):
   if not np.isscalar(w):
    w=np.repeat(w,J.shape[0]//len(w))
    M=J.T @ sp.diags(w*w)
   else:M=J.T*(w*w)
   self.h=self.h+M@J
   self.r=self.r+M@np.asarray(y).ravel()
 return System()
def fit(a,q,it=8,dense=False):
 T=a.n
 Wt=sp.diags(np.array([85,85,85,64,75,75,75.])**2)
 M=sp.kron(sp.csr_matrix(eye(T)+a.D1.T@a.D1*3.9**2+a.D2.T@a.D2*11**2),Wt,format='csr')
 for _ in range(it):
  E,W,C,J,jac,g=a.fk(q);u=addsys(M+a.I*1800,-M@q.ravel());j=blocks(J)
  u.add(j,a.W-W,.60)
  u.add(blocks(jac(E)*np.array([1,1,1,0,0,0,0])[None,None,:]),a.E-E,.32)
  u.add(a.D@j,a.D1@(a.W-W),2.45);u.add(a.DD@j,a.D2@(a.W-W),6.8)
  L=np.concatenate((g[0],g[1][:,:,None],g[2]),2)
  u.add(blocks(L),-logR(C),96.)
  p=W+mv(C,a.palm)
  u.add(a.T@a.D@blocks(jac(p)),a.T@(a.vel-a.D1@p).ravel(),11*a.sup[:-1])
  X,data=a.contact(q,not dense);d=data[:,:,0]
  k=np.argpartition(d,12,axis=1)[:,:12];i=np.arange(T)[:,None]
  n=data[i,k,1:4];v=X[i,k];h=d[i,k];gap=1.9-1.05*a.sup[:,None]
  active=(h<gap+.40)|(h==h.min(1)[:,None])
  wt=active/np.sqrt(active.sum(1)[:,None])
  wt[h==h.min(1)[:,None]]=1.
  wt*=np.where(h.min(1)[:,None]>gap+.4,.10,1.)
  wt*=h.min(1)[:,None]<gap+2.5
  normal=np.concatenate([np.cross(v-a.S[:,None],n)@g[0],np.cross(v-E[:,None],n)@g[1][:,:,None],np.cross(v-W[:,None],n)@g[2]],2)
  u.add(blocks(normal*wt[:,:,None]),wt*(gap-h),22 if dense else 11)
  delta=spsolve(u.h.tocsc(),u.r).reshape(T,7)
  q=a.limit(q+cliplen(delta,.14)*(.78 if _<4 else .54))
 return q
def start(a):
 up=np.tile([0.,0.,1.],(a.n,1));top=unit(up-.70*dot(up,a.axis)[:,None]*a.axis)
 seeds={'normal':None,'outer':unit(a.out+.16*a.front+.16*up),'top':unit(top+.18*a.out+.12*a.front),'oblique':unit(.70*a.out+.53*a.front+.78*top)}
 cand={};scores={}
 for name,d in seeds.items():
  q=fit(a,a.seed(d),10)
  E,W,*_=a.fk(q)
  h=a.contact(q)[1][:,:,0].min(1)
  scores[name]=np.mean((W-a.W)**2)+np.mean((E-a.E)**2)*.22+np.mean((q*80)**2)+np.mean(np.diff(q,axis=0)**2)*1e5+np.mean(np.minimum(h-1.,0)**2)*100
  cand[name]=q
  print('seed',a.s,name,round(scores[name],3),round(h.min(),3),flush=True)
 chosen=min(scores,key=scores.get)
 return fit(a,cand[chosen],5,True),dict(chosen=chosen,scores=scores)
def scene(c):
 orig=motion(c);src=source(c)
 x=body_raw(orig)
 with np.load(V/f'Cache/Anatomy/Delta/{c}.npz')as d:x[:,d['body_idx']]+=d['body']*1000
 obs=[obstacle(y)for y in x]
 return orig,src,x,obs
def run(c):
 t=time.perf_counter();h=refs(c);orig,src,x,obs=scene(c)
 details=[];rows=[];Q=[]
 for s in [0,1]:
  a=Arm(orig,s,x,obs,'auto');setup(a,src)
  for j,(r,v,b,l,ps,pl) in enumerate(zip(*a.ph)):
   rows.append(dict(clip=c,frame=j+1,side='LR'[s],source_radial_mm=r,source_step_smoothed_mm=v,coarse_gap_mm=a.d0[j],phase='support' if b else 'release' if l else 'avoid' if a.d0[j]<2 else 'free',support=ps,release=pl))
  q,meta=start(a);details.append(meta);Q.append(q)
 assert refs(c)==h
 savez(P/'seeds'/f'{c}.npz',q=Q)
 csvout(P/'seeds'/f'{c}.csv',rows)
 write(P/'seeds'/f'{c}.json',dict(start=details,time_s=time.perf_counter()-t))
if __name__=='__main__':run(sys.argv[1])
