from pathlib import Path
import numpy as np
T=Path(__file__).parent/'Temp'
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3-2*t)
def bind(o,k,kind='elbow',strength=.1,mm=28):
 # Interpolate the Robust Weight Transfer proposal only within original DEF group mass.
 a=np.load(T/(k+'_rwt.npz'));p=a['v'];w=a['w'];n=a['keys'];new=a['r'+str(mm)]
 ids=[i for i,key in enumerate(n) if key.startswith('DEF-')and key in o.vertex_groups]
 src=w[:,ids];dst=new[:,ids];den=dst.sum(1,keepdims=True)
 dst=np.where(den>1.e-6,dst*src.sum(1,keepdims=True)/np.maximum(den,1.e-6),src)
 x=abs(p[:,0]);z=p[:,2]
 if kind=='elbow':mask=smooth((x-155)/60)*smooth((310-x)/55)*smooth((z-1130)/55)*smooth((1290-z)/55)
 elif kind=='upper':mask=smooth((x-142)/43)*smooth((z-1150)/90)*smooth((1338-z)/65)
 elif kind=='cap':mask=smooth((x-147)/45)*smooth((z-1190)/70)
 elif kind=='back':mask=smooth((x-150)/40)*smooth((z-1160)/90)*smooth((1350-z)/65)*smooth((p[:,1]+18)/60)
 elif kind=='front':mask=smooth((x-153)/40)*smooth((z-1160)/90)*smooth((1350-z)/65)*smooth((-p[:,1]+20)/55)
 elif kind=='joint':
  elbow=smooth((x-155)/60)*smooth((310-x)/55)*smooth((z-1130)/55)*smooth((1290-z)/55)
  back=smooth((x-150)/40)*smooth((z-1160)/90)*smooth((1350-z)/65)*smooth((p[:,1]+18)/60)
  mask=np.maximum(elbow*.85,back)
 elif kind=='all':mask=np.ones(len(w))
 else:raise KeyError(kind)
 if kind!='all':
  j=np.load(T/(k+'_seam.npz'));ix=j['indices'];f=j['f']
  mask[ix]=0.
  for stage in [.1,.45,.78]:
   ix=np.unique(f[np.isin(f,ix).any(1)])
   mask[ix]=np.minimum(mask[ix],stage)
 z=src+strength*mask[:,None]*(dst-src)
 for i,j in enumerate(ids):
  vg=o.vertex_groups[n[j]]
  for u in np.flatnonzero((src[:,i]>0)|(dst[:,i]>0)):
   if z[u,i]>1.e-8:vg.add([int(u)],float(z[u,i]),'REPLACE')
   else:vg.remove([int(u)])
 o.data.update();o.update_tag()
 return int((np.abs(src-z).sum(1)>1e-6).sum())