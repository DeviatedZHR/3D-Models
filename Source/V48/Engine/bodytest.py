import sys,os
from pathlib import Path
p=Path(__file__).resolve().parents[1];sys.path[:0]=[str(p/'Anatomy'),str(p/'Validation')]
from drive import *
from concurrent.futures import ThreadPoolExecutor
import scan
q,paths,ranges=scan.surfaces(D);tree=scan.prepare((body['pos']*1000.,None,None,body['faces'],body['region']))
def test(k):
 a=np.fromfile(take(k),'<f4').reshape(-1,156,7)
 R,B=matrices(a);B*=1000
 with np.load(D.parent/'Validation/Results/Auto'/(k+'.npz'))as z:
  hit=z['totals'][:,:5,0].sum(1)>0
 idx=np.flatnonzero(hit|((np.arange(len(a))%10)==0))
 vals=np.arange(len(a))[idx]
 def one(i):
  x=lbs(body,R[i:i+1],B[i:i+1])[0]
  x[ix]+=np.rint(dx[i]*100)/100
  return scan.intersect(x,*tree)
 R=R[idx];B=B[idx]
 dx=np.concatenate([adapt(R[i:i+24],B[i:i+24])[0]for i in range(0,len(R),24)])
 with ThreadPoolExecutor(5)as pool:g=np.array(list(pool.map(one,range(len(idx)))))
 for j in [4,6]:
  h=g[:,1:4,j:j+2,0].sum((1,2))
  print(k,j,len(idx),sum(h>0),int(h.sum()),(vals[h>0]+1)[:8],flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:test(k)
