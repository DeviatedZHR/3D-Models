import os,sys,numpy as np,time
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent; Q=P.parent; S=Q/'Scratch/Overhead'; S.mkdir(exist_ok=True,parents=True)
os.environ['NUMBA_CACHE_DIR']=str(S/'cache')
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path[:0]=[str(Q/'Engine'),str(Q/'Anatomy')]
import build,drive
A=np.fromfile(P/'overhead.bin','<f4').reshape(-1,156,7)
start=time.perf_counter()
raw,p,q,caps,m,cost=build.calc(A,24)
print('solved',time.perf_counter()-start,flush=True)
pack={}
for k in p:
 pack[str(k)]=np.rint(p[k]*1.e5).astype(int)+np.rint(q[k]*1.e5).astype(int)
np.savez(S/'cloth.npz',**pack)
data=[drive.features(A[j:j+20])for j in range(0,len(A),20)]
np.savez(S/'body.npz',ix=drive.ix,body=np.rint(np.concatenate([v[0]for v in data])*100)*.01,shorts=np.rint(np.concatenate([v[1]for v in data])*100)*.01)
print('ready',time.perf_counter()-start)

