from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from hit535 import *
w=np.load(U/'film.npy',mmap_mode='r')
for f in [1,24,160,161,162]:
 p=w[f,len(v):len(v)+len(q)];s=tree(p,T)
 for n in ['0938','0959','0940']:
  g=F[fl==n];h=hits(s,tree(w[f],g))
  if not len(h):continue
  l=np.unique(g[h[:,1]]);ix=np.unique(T[h[:,0]])
  a=q[ix];b=v[l];print(f,n,len(h),[m.round().astype(int).tolist()for m in (a.min(0),a.max(0),b.min(0),b.max(0))])
  vals=[]
  for i in l:
   pt,no,_,d=s.find_nearest(w[f,i]);vals.append(round(np.dot(no,w[f,i]-pt),1))
  print(np.percentile(vals,[0,50,100]),'actual',w[f,l].mean(0).round(),p[ix].mean(0).round())
