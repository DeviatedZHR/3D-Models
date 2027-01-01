"""Export pressure as a small number of evaluated local modes. Skin deformations are unchanged."""
import sys,os
os.environ['OPENBLAS_NUM_THREADS']='3'
import numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parent
name=sys.argv[1]if len(sys.argv)>1 else 'v3'
a=np.load(p/'input.npz');T=a['T'];A=a['X'];N=a['N'];R=a['R'][1:];n=len(T)
D=np.load(p/(name+'.npy'));mask=np.load(p/(name+'_mask.npy'))
def sl(i):return slice(N[i],N[i+1])
def norm(q):return np.sqrt((q*q).sum(-1))
for k in (0,1,2,3,4,5,6,7,8,12,13,14):
 D[:,sl(k)]*=mask[:,0 if k in [6,7,8,14]else 1,None,None]
# Mode decomposition after linear skin inversion. DQ under-sleeves have a conservative cap.
output=dict(T=T,names=a['names'][:15]);stats={}
for k in range(15):
 q=sl(k);I=a[f'I{k}'];W=a[f'W{k}']
 B=D[:,q].copy()
 if not np.any(B):
  output[f'coef{k}']=np.zeros((n,0),'f')
  output[f'mode{k}']=np.zeros((0,B.shape[1],3),'f')
  continue
 for t in range(n):
  M=np.einsum('nijk,ni->njk',R[t][I],W)
  u,v,w=M.transpose(2,0,1);v1=np.cross(v,w);v2=np.cross(w,u);v3=np.cross(u,v)
  B[t]=np.stack([(z*B[t]).sum(1)for z in (v1,v2,v3)],axis=1)/np.maximum(1.e-4,(u*v1).sum(1))[:,None]
 A2=B.reshape(n,-1).astype('d')
 val,Q=np.linalg.eigh(A2@A2.T)
 ix=np.argsort(-val);ix=ix[val[ix]>.00004]
 vmax=(138 if k in (6,7,8)else 66 if k<12 else 24)
 ix=ix[:vmax]
 U=Q[:,ix];scale=np.abs(U).max(0)+1.e-7;U/=scale
 modes=(U*scale**2).T@A2
 output['mode%d'%k]=modes.reshape(len(ix),q.stop-q.start,3).astype('f')*.001;output['coef%d'%k]=U.astype('f')
 stats[k]=dict(name=str(output['names'][k]),modes=len(ix),max=float(norm(D[:,q]).max()),avg=float(norm(D[:,q]).mean()),nonzero=int(np.sum(norm(D[:,q]).max(1)>.01)),p99=float(np.percentile(norm(D[:,q]),99)),residual_mm=float(norm((A2-U@modes).reshape(B.shape)).max()),residual_mean_mm=float(norm((A2-U@modes).reshape(B.shape)).mean()))
 print(k,len(ix),round(stats[k]['residual_mm'],3),flush=True)
np.savez_compressed(p/'pressure.npz',**output)
(p/'pressure.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1),'utf8')
