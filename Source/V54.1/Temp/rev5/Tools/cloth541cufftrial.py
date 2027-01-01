from pathlib import Path
import sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent));from cuff541frame import align,pairs,T
for kw in pairs:
 k,s,w,star=kw;_,_,P,M,o=align(*kw);d=np.load(T/f'cuff{k}.npz')
 I=d['I'];J=d['J']
 old=np.load(T/f'cloth_{k}.npz')
 p=np.vstack([old['p'],d['D'][171,len(I):] @ M.T+o])
 print('seam',k,np.max(abs(p[-len(J):]-np.load(T/f'cloth_{s}.npz')['p'][J])))
 r=np.r_[I,len(old['p'])+np.arange(len(p)-len(old['p']))]
 li=r[d['F']].ravel()
 idx=np.arange(len(li)).reshape(-1,3)
 np.savez(T/f'cloth_C{k}.npz',p=p,li=li,idx=idx,polys=np.arange(len(idx)),uv=np.zeros((len(li),2)),uv0=np.zeros((len(li),2)))

