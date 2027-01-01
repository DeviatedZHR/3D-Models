from pathlib import Path
import numpy as np,sys
R=Path(__file__).resolve().parents[1];P=R.parent/'V53.14'
sys.path.append(str(P/'Tools'))
from tailor14 import loops
d=np.load(P/'Tools/dress14.npz');p=d['base'];f=d['f'];u=d['nu'].item();si=d['si'];sw=d['sw'];g=d['gap']
B=np.load(P/'Temp/base.npz')
D=B['0972p'][si]+g[:,None,None]*B['0972n'][si]
L=lambda x:np.linalg.norm(x,axis=-1)
arr=[a for a in loops(f) if p[a,2].min()>1200 and len(a)>145]
i=np.concatenate(arr);ip=np.concatenate([np.roll(a,1) for a in arr]);inn=np.concatenate([np.roll(a,-1) for a in arr])
F=f[:u];F=F[np.isin(F,i).any(1)]
def normal(q):
 a,b,c=q[F].transpose(1,0,2);return np.cross(b-a,c-a)
w=sw.copy()
cur=p.copy();base=normal(p);n0=base/L(base)[:,None];area0=L(base)
def stats(v):
 t=v[i];a=v[ip]-t;b=t-v[inn]
 an=np.degrees(np.arccos(np.clip((a*b).sum(1)/L(a)/L(b),-1,1)))
 return [*np.percentile(an,[50,90,95,99,100]).tolist(),int((an>25).sum())]
# Support is fixed to each original body's vertex, edge or triangle. Vertices cannot leave their original primitive.
U=(D[i,1:]-D[i,:1])*(sw[i,1:,None]>0)
V=np.linalg.pinv(U, rcond=1.e-6)
for step in range(20):
 t=cur[i];a=cur[ip]-t;b=cur[inn]-t
 delta=.72*(a*L(b)[:,None]+b*L(a)[:,None])/np.maximum((L(a)+L(b))[:,None],1e-6)
 dx=np.einsum('ni,nij->nj',delta,V)
 dw=np.c_[-dx.sum(1),dx]
 q=w[i]+dw
 total=q-sw[i]
 dis=L(np.sum(D[i]*total[:,:,None],1))
 bound=np.where(total<0,sw[i]*.64/np.maximum(1e-12,-total),1)
 step=np.minimum(np.minimum(1,.95/np.maximum(dis,1e-7)),bound.min(1))
 proposed=sw[i]+total*step[:,None]
 fac=np.ones(len(p))
 for trial in range(25):
  candidate=w[i]+fac[i,None]*(proposed-w[i])
  cur[i]=(D[i]*candidate[:,:,None]).sum(1)
  ratio=(n0*normal(cur)).sum(1)/area0
  bad=F[ratio<.57]
  if not len(bad):break
  fac[np.unique(bad)]*=.5
 assert ratio.min()>.56
 w[i]=candidate
print('before after',stats(p),stats(cur),ratio.min(),L(cur-p).max())
sel=i[L(cur[i]-p[i])>.00005]
print('moved',len(sel),np.percentile(L(cur[sel]-p[sel]),[50,90,95,100]))
np.savez(R/'Tools/inner15.npz',i=sel,coords=cur[sel],w=w[sel],stat=np.array([stats(p),stats(cur)]))

