"""Read only frozen witnesses. Candidate path must supply new pose/contact packets."""
from base import *
from functools import lru_cache
@lru_cache(maxsize=1)
def bodycache(k):return dict(np.load(R/f'Cache/Anatomy/Delta/{k}.npz'))
def anatomy(k,f,r,b):
 i=index(k,f);d=bodycache(k);ans={}
 for j,n in [(972,'body'),(973,'shorts')]:
  g=extra[j];p=lbs(g['pos'],g['ids'],g['weights'],r,b)
  t=np.zeros_like(p);t[d[n+'_idx']]=d[n][i]
  ans[j]=(p,t)
 return ans
@lru_cache(maxsize=1)
def hist():return li.read(stream('legacy'))
def fit(f):
 dx=np.zeros_like(xyz)
 for j,u,t,a in hist()[0]:
  if a[f-701]!=0:dx[j]+=u*(t*float(a[f-701]))
 dx[pairs[:,0]]=dx[pairs[:,1]]
 return dx
def fromrows(rows,i):
 x=np.zeros_like(xyz)
 for j,v in rows.get(i,[]):x[j]+=v.astype(float)*1e-5
 return x
@lru_cache(maxsize=3)
def packets(k,n):
 return li.decode(R/'Cache/SolverOutput'/n,owner,len(stream(k)))[0]
def addpanels(dst,label,k,f,r,b,an,ft=None,fn=None):
 p=dst[label]
 mapped=label.endswith('pose') or label.endswith('final')
 for j in [972,973]:
  dst[label+str(j)]=an[j][0]+an[j][1]*mapped
 dst[label+'974']=p[extra[974]['anchors']]
 g=extra[975];a=g['anchors'];m=a>=0
 h=g['pos'] if ft is None else g['pos']+np.einsum('iq,iqj->ij',g['fade_weight'],ft[g['fade_index']])
 raw=lbs(h,g['ids'],g['weights'],r,b)
 q=raw.copy()
 if mapped:q+=np.einsum('iq,iqj->ij',g['body_weight'],an[972][1][g['body_index']])
 q[m]=p[a[m]]
 if mapped and fn is not None:q=fn(raw,q);q[m]=p[a[m]]
 dst[label+'975']=q
def old(k,f):
 r,b=at(k,f);i=index(k,f); an=anatomy(k,f,r,b)
 raw=lbs(xyz,ids,w,r,b)
 ft=None
 if k=='legacy':
  ft=fit(f)
  mid=lbs(xyz+ft,ids,w,r,b)
  end=mid+fromrows(hist()[1],i)+fromrows(packets(k,'legacy-overlay.gz'),i)
 else:
  mid=raw+fromrows(packets(k,k+'-pose.gz'),i)
  end=mid+fromrows(packets(k,k+'-collision.gz'),i)
 dst={}
 for l,q in zip(['raw','pose','final'],[raw,mid,end]):
  q[pairs[:,0]]=q[pairs[:,1]];dst['old'+l]=q
  addpanels(dst,'old'+l,k,f,r,b,an,None if l=='raw' else ft)
 return dst
def write(k,f,data,path):
 path.mkdir(exist_ok=True)
 np.savez_compressed(path/f'{k}-{f:03d}.npz',**{n:p.astype('<f4')for n,p in data.items()})
if __name__=='__main__':
 for k,f in [('guide',7),('overhead',26),('seat',107),('left',63),('legacy',749)]:
  rows=old(k,f);rows.update({n[3:]:q for n,q in rows.items()})
  write(k,f,rows,D/'Pilot')
  print(k,f,'dry',flush=True)
