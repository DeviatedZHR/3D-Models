"""Extract coherent low-frequency displacement from simulated cloth only. Unit mm."""
from proxy import *
from scipy.ndimage import gaussian_filter1d
from pose import smooth
def residual(src,k):
 q=np.load(T/('pr_'+k+'.npz'))['p']
 a=np.load(T/(src+'.npz'))[k]
 assert len(a)==172
 return a-q
def taps(q,lo=.85,hi=9.):
 s=gaussian_filter1d(q,lo,axis=0)
 r=s-gaussian_filter1d(q,hi,axis=0)
 window=smooth(np.minimum(np.arange(len(q)),np.arange(len(q))[::-1])/6.)
 return r*window[:,None]
def cap(x,r):
 d=np.linalg.norm(x,axis=1,keepdims=True)
 return np.tanh(d/r)*r*x/np.maximum(d,1.e-7)
def curves(ppf='ppf/ppfFlow'):
 p=residual(ppf,'out')
 q=residual(ppf,'in')
 # At the lower three rows select the coherent pendulum mode shared by the two layers.
 outer=p.reshape(172,-1,11,3)[:,:,:3].mean((1,2));inner=q.reshape(172,-1,11,3)[:,:,:3].mean((1,2))
 D=(outer+inner)/2
 skirt=taps(D,1.25,8.5)*[1.0,.83,.1]
 # Retain the static contact adjustment for seated compression.
 v=load('out')[0];dh=v[:,1476,2]-v[:,2048,2]
 skirt=cap(4.0*skirt,7.)*(1-smooth((dh-76.)/38.))[:,None]
 out={}
 for k in ['0948','0950']:
  raw=residual('silk2' if k=='0948' else 'silk1',k)
  u=raw.reshape(172,14,4,3)[:,-4:].mean((1,2))
  y=taps(u,1.36,8.0)
  y[:,1]*=.44;y[:,2]*=.25
  out[k]=cap(1.8*y,6.5)
 out['hem']=skirt
 return out
def masks():
 a={}
 for k in ['in','out','rim','side','mid']:
  v=load(k)[0][-1]
  a[k]=smooth((910.-v[:,2])/124.)
 for k,z in [('0948',1250.),('0950',1228.)]:
  v=load(k)[0][-1]
  a[k]=smooth((z-v[:,2])/(z-v[:,2].min()))
 return a
if __name__=='__main__':
 d=curves();w=masks()
 for k,y in d.items():
  for level in [slice(0,130),slice(130,172)]:
   a=y[level];amp=np.linalg.norm(a,axis=1)
   print(k,len(a),'p50,95,100',np.percentile(amp,[50,95,100]).round(2),'peak',amp.argmax(),a[amp.argmax()].round(1))
 np.savez(T/'motion.npz',**d)
 np.savez(T/'masks.npz',**w)