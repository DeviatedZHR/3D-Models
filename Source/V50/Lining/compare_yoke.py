"""Optional V49-only source check. V50 replay and acceptance do not depend on V49.
Pass the untouched split project's path on the command line. No bytecode is written there.
"""
import sys,os,hashlib,csv,json
from pathlib import Path
sys.dont_write_bytecode=True
folder=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'Physics/engine'))
os.environ.setdefault('NUMBA_CACHE_DIR',str(folder/'__pycache__'))
import skin as src
from legacy_input import read
import numpy as np
from scipy.spatial.transform import Rotation
from triangle import skin,build_forest,refit,crossing,njit
from concurrent.futures import ThreadPoolExecutor
@njit(cache=True,nogil=True)
def pairs(V,T,N,r,labels,zone):
    b=refit(V,T,N)
    out=np.zeros(4)
    stack=np.zeros((128,2),np.int32)
    n=1;stack[0,0],stack[0,1]=r[0],r[1]
    while n:
        n-=1;x=stack[n,0];y=stack[n,1]
        if b[x,0]>b[y,3] or b[x,3]<b[y,0] or b[x,1]>b[y,4] or b[x,4]<b[y,1] or b[x,2]>b[y,5] or b[x,5]<b[y,2]:continue
        if N[x,2]==0 or N[y,2]==0:
            if N[x,2]==0 and (N[y,2]>0 or N[x,0]-x>=N[y,0]-y):
                stack[n,0],stack[n,1]=x+1,y
                stack[n+1,0],stack[n+1,1]=N[x,1],y
            else:
                stack[n,0],stack[n,1]=x,y+1
                stack[n+1,0],stack[n+1,1]=x,N[y,1]
            n+=2;continue
        for i in range(N[x,1],N[x,1]+N[x,2]):
            for j in range(N[y,1],N[y,1]+N[y,2]):
                _,_,L,_=crossing(V,T,i,j)
                if L>0:out[zone[j] if labels[i] else 3]+=L
    return out
s=src.sel(947)
B=dict(np.load(root/'Physics/Anatomy/body.npz'))
n=len(B['pos'])
V=np.concatenate([B['pos'],src.xyz[s]])*1000.
T=np.concatenate([B['faces'],src.tris(947)+n]).astype('i')
W=np.concatenate([B['weights'],src.w[s]]).astype(float)
I=np.concatenate([B['ids'],src.ids[s]]).astype('i')
ix,N,rt=build_forest(V,T,(T[:,0]>=n).astype('i'))
r=np.array(list(rt.values()),'i')
T=T[ix];tt=B['region'][np.minimum(n-1,T)]
labels=np.where(tt[:,1]==tt[:,2],tt[:,1],tt[:,0])<=3
X=V[T].mean(1)
zone=np.where(X[:,2]>1384,2,np.where(X[:,1]>10,1,0))
def run(path):
    A=np.fromfile(path,'<f4').reshape(-1,156,7)
    rot=Rotation.from_quat(A[:,:,:4].reshape(-1,4)).as_matrix().reshape(-1,156,3,3)
    trans=(A[:,:,4:]-np.einsum('nbij,bj->nbi',rot,src.bind))*1000
    M=np.concatenate([rot,trans[...,None]],3)
    d=dict(np.load(root/'Cache/Anatomy/Delta'/(path.stem+'.npz')))
    fit=np.zeros((len(A),s.stop-s.start,3))
    extra=np.zeros_like(fit)
    if path.stem=='legacy':
        blocks,contacts=read(A)
        for idx,v,scale,q in blocks:
            h=(idx>=s.start)&(idx<s.stop)
            if h.any():fit[:,idx[h]-s.start]+=v[None,h]*(q[:,None,None].astype(float)*scale*1000)
        for f,items in contacts.items():
            for idx,v in items:
                h=(idx>=s.start)&(idx<s.stop)
                extra[f,idx[h]-s.start]+=v[h]*.01
    def step(f):
        P=V.copy();P[n:]+=fit[f]
        Y=skin(P,I,W,M[f]);Y[n:]+=extra[f]
        Y[d['body_idx']]+=d['body'][f].astype(float)*1000
        return pairs(Y,T,N,r,labels,zone)
    with ThreadPoolExecutor(3)as pool:out=np.array(list(pool.map(step,range(len(A)))))
    print(path.stem,len(A),(out>0).sum(0),int((out[:,:3]>0).any(1).sum()),flush=True)
    return [[path.stem,i+1,*x] for i,x in enumerate(out)]
if __name__=='__main__':
    assert src.meta['assetHash']!=json.loads((folder.parent/'Model/Web/static-full.json').read_bytes())['assetHash']
    paths=sorted((root/'Motion/Clips').glob('*.bin'))
    rows=sum([run(path)for path in paths],[])
    with (folder/'baseline_yoke.csv').open('w',newline='')as o:
        w=csv.writer(o);w.writerow(['track','sample','bib_front_vs_body_sum_mm','bib_back_vs_body_sum_mm','neck_vs_body_sum_mm','bib_vs_limbs_sum_mm']);w.writerows(rows)
    print(src.meta['assetHash'])

