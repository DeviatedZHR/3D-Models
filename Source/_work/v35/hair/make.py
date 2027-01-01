from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'shared/v32'))
from seg import *
from scipy.interpolate import CubicSpline
v=root/'v35/hair'
base=np.load(root/'v34/final.npz')
d32=np.load(root/'shared/v32/delta.npz')
Q=V+1000*d32['18656_d'];P=Q.copy()
x,y,z=Q.T
other=np.concatenate([base[k]for k in base.files if not k.endswith('_F') and k!=base.files[0]])
sd=cKDTree(other).query(Q)[0]
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-7)
def step(x):
 x=np.clip(x,0.,1.);return x*x*(3-2*x)
def length(x):return np.linalg.norm(x,axis=-1)
def safe(x,r):return x*np.minimum(1.,r/np.maximum(.01,length(x)))[:,None]
def g(x,w):return np.exp(-np.square(x/w))
def tris(X):return np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])
# width axis, section centre ridge, taper, mid-arc offset, tip sweep, degree of PMX recovery
models={
15547:((.75,.66),3.95,.16,(-.2,-1.7,-1.),(0.,-4.0,-3.2),.18),
17047:((.1,1.),4.0,.16,(-1.,.5,.8),(1.7,-4.5,-3.4),.36),
11731:((.02,1.),2.8,.10,(1.55,-.3,-.9),(.0,-2.3,-2.),.14),
11742:((.62,1.),1.75,.18,(.7,.2,1.),(0.,-2.8,1.),.06),
14652:((.35,1.),2.3,.10,(2.05,3.1,1.),(-1.5,4.7,1.6),.23),
14811:((.3,1.),1.35,.1,(-.3,-1.,1.),(-3.8,-1.6,1.),.21),

14044:((-.42,1.),1.3,.05,(1.,-1.,.3),(1.,1.,-1.1),.18),
17795:((-.2,1.),.45,.1,(-2.,-1.2,.1),(-5.,-3.,-2.),.18),
18011:((.5,1.),.7,.12,(.2,1.,-.8),(-.8,-1.,-2.8),.17),
12119:((.51,1.),1.73,.2,(1.8,-.8,-.6),(1.5,-2.6,-2.1),.08),
976:((-.23,1.),2.5,.16,(.1,-2.0,.1),(-1.,-.7,-3.1),.09),
1895:((-.44,1.),2.35,.12,(.9,-1.15,.25),(.8,-2.2,-3.35),.11),
535:((-.32,1.),1.4,.1,(1.,1.,1.),(.9,1.6,2.5),.08),
616:((-.4,1.),1.45,.04,(-.5,2.5,1.),(-.9,4.2,-.7),.13),
488:((.1,1.),1.25,.04,(1.,-3.,0.),(.1,-4.55,-1.),.14),
1182:((-.2,1.),1.,.06,(-.75,2.,0),(-.4,1.75,1.1),.15),
1347:((-.24,1.),1.7,.08,(-.4,-.5,0.),(-1.,-3.,1.9),.1),
144:((.1,1.),.45,.16,(1.7,1.,.8),(3.8,-2.3,-1.9),.2),
449:((.05,1.),.46,.13,(-2.,.8,.1),(-2.,2.7,-1.),.17),
0:((-.1,1.),.5,.2,(1.7,.9,-.9),(2.15,-.5,-2.1),.12),
3:((-.1,1.),.5,.19,(1.45,1.,-.3),(1.6,-.4,-2.6),.18),
}
ridge=np.zeros(len(Q));I=np.zeros(len(Q));J=np.zeros(len(Q))
for ids in seg(1543):
 ix=ids[0]
 if ix not in models:continue
 axis,arch,cut,mid,end,pmx=models[ix];axis=norm(np.array([*axis,0.]))
 rad=np.array([axis[1],-axis[0],0.])*np.sign(np.mean(x[ids]))
 u=Q[ids]@axis;h=z[ids];l=h.min();top=h.max()
 knots=np.linspace(l+2.,top-1.,max(7,int((top-l)/10)+1));ctr=[];wid=[]
 E1=E[np.isin(E,ids).all(1)];pair=Q[E1];ext=pair[:,1]-pair[:,0]
 for a in knots:
  t=(a-pair[:,0,2])/(ext[:,2]+1e-9);M=(pair[:,0]+ext*t[:,None])[(t>0)&(t<1)]@axis
  if len(M)<2:M=u[abs(h-a)<9]
  low,high=np.percentile(M,[1.,99.])
  ctr.append((low+high)*.5);wid.append((high-low)*.5)
 def spline(val):return CubicSpline(knots,val,bc_type='natural')(np.clip(h,knots[0],knots[-1]))
 C=spline(ctr);W=np.maximum(2.,spline(wid));B=np.clip((u-C)/W,-1,1);hang=step((top-h)/min(47.,(top-l)*.45))
 t=(top-h)/(top-l)
 a=hang*step(W/8.)*step((h-l)/14.)
 cross=np.maximum(0.,1-B*B)
 offset=(cross-.27)*arch*a
 # Sweep and decrease the flattened lower margin, not a shell extrusion
 sweep=step((t-.20)/.80)*step((h-l)/8.)+.41*hang
 sweep=sweep*cut*W
 curl=hang*(1-step((t-.53)/.47))
 M=offset[:,None]*rad-(sweep*B)[:,None]*axis + np.outer(curl,mid)+np.outer(step((t-.28)/.72),end)
 M+=safe(R[ids]-Q[ids],12)*pmx*hang[:,None]
 P[ids]+=M
 ridge[ids]=a*(cross-.50);J[ids]=a;I[ids]=ix
# Blend only the displacement, using edge lengths and welds as constraints
i,j=np.r_[E,E[:,::-1]].T;wt=length(Q[i]-Q[j]).clip(.4,12)**(-.8)
A=coo_matrix((wt/np.bincount(i,wt,minlength=len(Q))[i],(i,j)),shape=(len(Q),len(Q))).tocsr()
def smooth(v,n,k):
 for _ in range(n):v=v*(1-k)+(A@v)*k
 return v
D=(P-Q)*step((sd-.8)/5.8)[:,None]
D=smooth(D,4,.38)
D*=step((sd-.45)/3.8)[:,None]
# Preserve microscopic existing sliver triangles by transporting their 1-ring coherently.
for idx,seed,radius in [(1895,(-59.7,-70.7,1419.5),4.5),(11742,(68.9,-17.6,1431.4),5.2)]:
 r=length(Q-seed)
 centre=D[np.argsort(r)[0]].copy()
 D+=(centre-D)*(step((radius*2-r)/radius)*(I==idx))[:,None]
# local surface inversion constraints
N0=tris(Q);LN=length(N0);N=norm(N0)
for m in range(65):
 W=tris(Q+D);L=length(W);c=(N*norm(W)).sum(1);r=L/LN.clip(1e-12)
 bad=(LN>1.e-7)&((c<.64)|(r<.56)|(r>1.78))
 if not np.any(bad):break
 for face in T[bad]:
  pt=Q[face].mean(0);vel=D[face].mean(0)
  a=np.where((abs(Q-pt)<16.).all(1))[0];sigma=np.clip(1.55*length(Q[face]-pt).max(),1.25,7.)*(1.+m*.02)
  D[a]+=(vel-D[a])*(.65*g(length(Q[a]-pt),sigma))[:,None]
print('quality',m,bad.sum(),c.min(),r.min(),r.max())
mask=d32['18656_mask'].copy();mask[:,0]=np.clip(mask[:,0]+smooth(ridge,3,.37)*.46,.04,1.)
mask[:,1]=np.clip(mask[:,1]+smooth(J,3,.37)*.055,0,1.)
tang=d32['18656_tan']
nt=np.zeros_like(Q)
for q in range(3):np.add.at(nt,T[:,q],norm(tris(Q+D)))
nt=norm(nt)
M=tang-nt*(tang*nt).sum(1)[:,None]*smooth(J,4,.5)[:,None]*.62
delta=(norm(M)-tang)*smooth(J,3,.6)[:,None]
print('change',np.percentile(length(D),[50,90,95,99,100]))
np.savez(v/'delta.npz',D=D*.001,mask=mask,tan=tang+delta,Q=Q,labels=I,source_hash=source['sha256'])