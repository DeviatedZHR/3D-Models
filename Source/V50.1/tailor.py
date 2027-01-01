"""Static panel construction. Only rest-space metrics and anatomical landmarks drive this stage."""
from base import *
def quant(t):
 t=np.clip(t,0,1)
 j=np.argsort(-t,kind='stable',axis=1)[:,:4];a=np.take_along_axis(t,j,axis=1)
 a/=a.sum(1)[:,None]
 a=np.rint(a*65535).astype(int);a[:,0]+=65535-a.sum(1);j[a==0]=0
 return j.astype('uint8'),a/65535.
def groups(k):
 p=xyz[sel(k)]
 _,ix,inv,ct=np.unique(p,axis=0,return_index=True,return_inverse=True,return_counts=True)
 return [np.flatnonzero(inv==j)for j in np.flatnonzero(ct>1)]
copies={k:groups(k) for k in pieces}
def create(delta=-.005,rear=.002,main=.767,scap=.175,extraX=-.0005,drop=.003,atten=.203,lateral=.022):
 out={}
 rig=read(R/'Rig/cloth50.json')['mapping']
 newP=xyz.copy();newJ=ids.copy();newW=w.copy()
 for k in [937,938,939,940,943]:
  sl=sel(k);p=xyz[sl];sg=np.sign(p[:,0]); x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]
  arm=np.where(sg>0,37,64)
  a=bind[arm]
  axis=unit(bind[arm+2]-a);t=((p-a)*axis).sum(1)
  # Gradual turn from the scapular fold to the upper arm. Both lips use the
  # same continuous 3-bone distribution even on opposite sides of a UV split.
  armpit=np.exp(-((x-.122)/.041)**2-((z-1.235)/.047)**2-((y-.025)/.034)**2)
  post=smooth((y+.005)/.038)*np.exp(-((x-.112)/.049)**2-((z-1.247)/.063)**2)
  cuff=smooth((t-.102)/.110)
  W=np.zeros((len(p),156));i=np.arange(len(p))
  np.add.at(W,(i[:,None],ids[sl]),w[sl])
  m=smooth((x-.056)/.052)*smooth((z-1.152)/.068)*smooth((.122-y)/.053)*smooth((y+.083)/.055)
  if k in [938,939]:m=np.maximum(m,smooth((.23-t)/.12))
  m*=smooth((.245-t)/.105)
  # Keep upper sleeve from inheriting the long, offset helper bone at the seam.
  outer=smooth((x-.110)/.077)
  outer*=smooth((.065-y)/.029)
  A=main+.12*outer+.08*cuff
  S=scap*(1-.60*outer)*(1-.8*cuff)
  # Recut the inner fold in the plane of the scapula. Give the narrow
  # gusset a graded transition to the ribs, independent of helper bones.
  rib=smooth((.141-x)/.052)*smooth((y+.061)/.042)*smooth((.061-y)/.048)*smooth((1.310-z)/.052)
  reduced= atten*smooth((.143-x)/.052)*smooth((.056-y)/.063)*smooth((1.31-z)/.06)
  A-=reduced;S+=reduced*.35
  chest=np.maximum(.018,1-A-S);A=1-S-chest
  G=np.zeros_like(W)
  G[i,arm]=A;G[i,arm-1]=S;G[:,3]=chest
  v=W*(1-m[:,None])+G*m[:,None]
  P=p.copy()
  fold=np.exp(-((x-.112)/.051)**2-((z-1.241)/.048)**2-((y-.005)/.041)**2)*smooth((.061-y)/.028)
  P[:,1]+=(delta*fold+rear*post*smooth((.055-y)/.028))
  P[:,2]-=drop*fold
  P[:,0]+=sg*(extraX*fold+lateral*rib+.0018*fold*np.exp(-((x-.104)/.016)**2-((y-.010)/.011)**2))
  # Sleeve return edge, leave throat and bib outside the underarm rest operation.
  P=p+(P-p)*smooth((x-.049)/.044)[:,None]
  # Extend the rear coat allowance and take in the opposite sleeve lip,
  # retaining the top of the intentional opening and the elbow folds.
  sideband=np.exp(-((y-.019)/.033)**2-((z-1.215)/.035)**2)
  lower=sideband*np.exp(-((x-.105)/.029)**2)
  returnLip=sideband*np.exp(-((x-.15)/.025)**2)
  P[:,0]+=sg*(.006*lower-.004*returnLip)*smooth((1.246-z)/.022)
  P[:,1]+=.002*returnLip
  idx=np.flatnonzero(m>1e-6)
  newJ[sl][idx],newW[sl][idx]=quant(v[idx])
  newP[sl][idx]=P[idx].astype('<f4')
 for q in [newP,newJ,newW]:q[pairs[:,0]]=q[pairs[:,1]]
 h=D/'Inner/patch.npz'
 if h.exists():
  with np.load(h) as a:
   for nm,q in [('P',newP),('J',newJ),('W',newW)]:
    if nm+'946'in a:q[sel(946)][a['id946'].astype(int)]=a[nm+'946']
 for k in pieces:
  sl=sel(k)
  for gp in copies[k]:
   # Only merge authored split vertices with originally identical bind position and weights.
   if not np.allclose(w[sl][gp],w[sl][gp[0]],atol=1e-5) or not np.all(ids[sl][gp]==ids[sl][gp[0]]):continue
   for q in (newP,newJ,newW):q[sl][gp]=q[sl][gp[0]]
  mask=(newP[sl]!=xyz[sl]).any(1)|(newJ[sl]!=ids[sl]).any(1)|(np.abs(newW[sl]-w[sl])>1.e-8).any(1)
  ii=np.flatnonzero(mask)
  out['id'+str(k)]=ii
  for t,q in [('P',newP),('J',newJ),('W',newW)]:out[t+str(k)]=q[sl][ii]
  for g in np.unique(np.asarray(rig[str(k)])[ii]):
   sel0=np.flatnonzero(np.asarray(rig[str(k)])==g)
   if len(sel0)>1:
    for q in (newP,newJ,newW):assert np.all(q[sl][sel0]==q[sl][sel0[0]]),(k,g)
 anchors=extra[974]['anchors']
 out.update(id974=np.arange(len(anchors)),J974=newJ[anchors],W974=newW[anchors],P974=newP[anchors])
 for q in [newP,newJ,newW]:assert np.all(q[pairs[:,0]]==q[pairs[:,1]])
 return out,newP,newJ,newW
if __name__=='__main__':
 patch,*_=create();np.savez_compressed('patch.npz',**patch)
 print({k:len(v)for k,v in patch.items()if k.startswith('id')})
