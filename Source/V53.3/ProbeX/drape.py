from pathlib import Path
exec((Path(__file__).parent/'fit.py').read_text('utf8').split('A,pA=test')[0])
data=np.load(R/'fit.npz')
f0=data['new']
# Preserve donor indexing. Use a cotangent-free edge relaxation on position offsets, not smoothing the reference surface itself.
q0=q.copy()
_,ind,iv=np.unique(q.round(2),axis=0,return_index=True,return_inverse=True)
iv=iv.reshape(-1);u=q[ind];ff=iv[G];m=len(u)
E=np.unique(np.sort(np.c_[ff.ravel(),np.roll(ff,-1,1).ravel()],axis=1),axis=0)
E=np.vstack((E,E[:,::-1]));i,j=E.T
W=norm(u[i]-u[j]);a0=1/np.maximum(1.0,W)
den=np.bincount(i,weights=a0,minlength=m)
def avg(v):
 return np.array([np.bincount(i,weights=a0*g[j],minlength=m)for g in v.T]).T/np.maximum(.001,den[:,None])
def reg(base,ref):
 b=tree(ref,f);z=base.copy()
 for i0,pt in enumerate(base):
  h,normal,idx,d=b.find_nearest(pt.tolist())
  if not h:continue
  z[i0]=h
 return z-base
np.seterr(invalid='raise')
target=reg(u,f0)
active=np.zeros(m,bool);active[ff]=True
d0=target*.54
d0[~active]=0.
fingers=(abs(u[:,0])>370)&(u[:,2]<975)
C,P=test(q,G);print('origin',C)
coef=np.full(m,.62)
coef[fingers]=.33
best=1e9
for it in range(24):
 d=d0.copy()
 for i0 in range(45):
  d=(coef[:,None]*target+avg(d)*1.3)/(coef[:,None]+1.3)
  d[~active]=0.
 q1=(u+d)[iv]+q-u[iv]
 C,P=test(q1,G)
 score=sum(C[k] for k in gar)
 if score+C['self']*.6<best:
  best=score+C['self']*.6;result=q1.copy();BC=C
 if it in [0,4,10,23]:print(it,C,flush=True)
 if not score:break
 risk=np.zeros(m)
 for k,t in P.items():
  if k=='self' or not len(t):continue
  risk[ff[np.unique(np.array(t)[:,0])]]=1
 for i0 in range(2):risk=np.maximum(risk,avg(risk[:,None])[:,0]*.8)
 coef+=risk*.6
 n=normals(f0,f);b=tree(f0,f)
 for i0 in np.flatnonzero(risk>.01):
  pt=u[i0]+d[i0];h,normal,idx,dep=b.find_nearest(pt.tolist())
  target[i0]=(np.array(h)-u[i0])-(min(2.4,.27*(it+1))*risk[i0])*np.array(normal)
 d0=d
np.save(R/'X2.npy',result)
mp=json.loads((R/'audit.json').read_bytes());mp['X2']=BC
t=norm(result-q)[G.ravel()];mp['adapt_mm']=np.percentile(t,[50,95,100]).tolist()
(R/'audit.json').write_text(json.dumps(mp,indent=1))
print(BC,mp['adapt_mm'])
