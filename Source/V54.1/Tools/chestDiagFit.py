from chestDiagView import *
from scipy.optimize import minimize
rgb=np.array(Image.open(T/'refNeck/image.png').convert('RGB'),dtype='f')
r,gr,b=rgb.transpose(2,0,1)
Y,I=np.indices(gr.shape)
bg=(I>410)&(abs(r-63)<1.5)&(abs(gr-63)<1.5)&(abs(b-63)<1.5)
bg2=(I<482)&(Y>260)&(I>282)&(abs(r-63)<1.5)&(abs(gr-63)<1.5)&(abs(b-63)<1.5)
bg|=bg2
ribbon=(I<193)&(Y>230)&(r>55)&(r/b.clip(1)>.56)
tr=(I>=269)&(I<373)&(Y>139)&(Y<261)&(r>74)&(r/b.clip(1)>.63)
metal=(I<137)&(Y<225)&(r>49)&(r/b.clip(1)>.74)
white=(I>70)&(Y<139)&(r>77)&(r/b.clip(1)>.7)
screen=(I>281)&(Y>=40)|(I>473)
def fmt(x):return np.asarray(x)
tag=np.zeros(len(names),'i')
for i,key in enumerate(names):
 if key=='0000':tag[i]=1
 if key in ['Metal','Seat','Pin']:tag[i]=2
 if key in ['0948','0949','0950']:tag[i]=3
 if key in ['0972','Dress']:tag[i]=4
ll=tag[ids]
sel=(p[f,0].max(1)>-118)&(p[f,2].min(1)<1560)&(p[f,2].max(1)>1000)
pick,idx=np.unique(f[sel].ravel(),return_inverse=True)
freq=np.bincount(ll)
print(freq,flush=True)
ff=idx.reshape(-1,3);ll=ll[sel]
pp=p[pick]
def paint(x,h):
 w=602//h;l=449//h
 xy=project(pp,x);xy[:,:2]=xy[:,:2]/h-.5
 dep,ix=draw(xy,ff,ll,w,l);return shown(dep)
def loss(x,h=3):
 v=paint(x,h);m=np.s_[h//2:(449//h)*h:h,h//2:(602//h)*h:h]
 t0=(np.count_nonzero(((v==9)^bg[m])&screen[m]))
 t1=4*np.count_nonzero((v==1)^tr[m])
 t2=2*np.count_nonzero(((v==2)^metal[m])&(I[m]<130)&(Y[m]>60))
 t3=1.3*np.count_nonzero(((v==3)^ribbon[m])&(Y[m]>=230)&(I[m]<193))
 t4=np.count_nonzero(((v==4)^white[m])&(I[m]>140)&(Y[m]<133))
 return (t0+t1+t2+t3+t4)*h*h
xbase=np.array([39.,-7.,1.7,204.,225.,.06]);mx=np.array([3.,2.,.04,6.,6.,.35])
if __name__=='__main__':
 for stage,scale in [(3,1.0),(2,.65),(1,.3)]:
  print('start',xbase,loss(xbase,stage),flush=True)
  simplex=np.vstack([np.zeros(6),np.eye(6)])
  res=minimize(lambda t:loss(xbase+mx*scale*t,stage),np.zeros(6),method='Nelder-Mead',options={'maxiter':124,'initial_simplex':simplex,'xatol':.03,'fatol':25.})
  xbase+=mx*scale*res.x
  print(stage,xbase,res.fun,flush=True)
  mark(xbase,f'fit{stage}')
  np.save(T/f'chestDiagfit{stage}.npy',xbase)
