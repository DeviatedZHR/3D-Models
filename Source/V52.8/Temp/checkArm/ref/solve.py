from pm import *
from scipy.spatial.transform import Rotation
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
drv=np.load(D/'drv.npz')
def norm(x):return x/np.linalg.norm(x)
def align(x,y):
 a,b=norm(x),norm(y)
 v=np.cross(a,b)
 return Rotation.from_rotvec(np.arctan2(np.linalg.norm(v),a@b)*v/max(np.linalg.norm(v),1e-10)).as_matrix()
def solve(m,s):
 sk,loc,n,ids,w,p=[m[x] for x in ['bones','loc','n','ids','ws','p']]
 rs=np.zeros((len(sk),3,3));qs=np.zeros_like(loc);spec={};shift={}
 for side,pref in [('R','右'),('L','左')]:
  u=s[0]+side
  sh=n.index(pref+'肩')
  spec[sh]=drv[u+'ShoulderM']
  if s=='U50':shift[sh]=drv[u+'Shoulder']-drv['R'+side+'Shoulder']
  for a,b,f in [('腕','ひじ','UpperArm_1'),('ひじ','手首','Forearm_1'),('手首','中指１','Wrist')]:
   i,j=n.index(pref+a),n.index(pref+b)
   t=drv[u+f+'M']
   spec[i]=align(t@(loc[j]-loc[i]),drv[u+f+'T']-drv[u+f])@t
 # Relative axial motion at each twist bone in the source pose is identity.
 done=set()
 def fk(i):
  if i in done:return
  pr=sk[i]['par']
  if pr>=0:fk(pr)
  rs[i]=spec[i] if i in spec else rs[pr] if pr>=0 else np.eye(3)
  qs[i]=loc[i] if pr<0 else qs[pr]+rs[pr]@(loc[i]-loc[pr])
  if i in shift:qs[i]+=shift[i]
  done.add(i)
 for i in range(len(sk)):fk(i)
 assert ((ids<0)&(w>1e-5)).sum()==0
 assert np.max(abs(w.sum(1)-1))<1.e-5
 v=np.sum(w[:,:,None]*(qs[ids]+np.einsum('vnij,vnj->vni',rs[ids],p[:,None,:]-loc[ids])),axis=1)
 return v,qs,rs
def facts(m):
 n,p,f,w,ids=[m[x] for x in ['n','p','f','ws','ids']]
 mm=np.zeros(len(f),'i')
 for j,t in enumerate(m['mats']):mm[t[2]:t[3]]=j
 c,cc=connected_components(coo_matrix((np.ones(3*len(f)),(f.ravel(),np.roll(f,1,axis=1).ravel())),shape=(len(p),len(p))),directed=False)
 a=ids[np.arange(len(ids)),w.argmax(1)]
 return mm,cc,a
if __name__=='__main__':
 for k in 'DX':
  m=pm(k)
  n,p,f,w,ids=[m[x] for x in ['n','p','f','ws','ids']]
  mm,cc,bi=facts(m)
  data=dict(p=p,f=f,mm=mm,cc=cc,bi=bi,n=n,ids=ids,w=w)
  for s in ['R','U','U50']:
   v,q,r=solve(m,s)
   data[s]=v;data[s+'q']=q;data[s+'r']=r
   print(k,s,'shoulder elbow wrist',q[[59,62,65]].round(1).tolist())
  g=[85] if k=='D' else [83,85,82,84]
  for j in g:
   u=bi==j;v=data['R'][u]
   print(k,n[j],u.sum(),'weight',w[u].max(1).min(),'range',v.min(0).round(1),v.max(0).round(1),'avg',v.mean(0).round(1),'u',data['U'][u].mean(0).round(1),'u50',data['U50'][u].mean(0).round(1))
  with (D/f'{k}parts.txt').open('w',encoding='utf8') as h:
   for c in np.unique(cc):
    mask=(cc==c)
    if mask.sum()<30:continue
    ctr=p[mask].mean(0)
    if ctr[0]>100 or ctr[2]<1000 or ctr[2]>1450:continue
    ids,ct=np.unique(bi[mask],return_counts=True);j=ct.argsort()[::-1][:6]
    mat=mm[cc[f[:,0]]==c]
    if not len(mat):continue
    print(c,len(p[mask]),np.median(mat).astype(int),ctr.round(1),[n[ids[t]]+':'+str(ct[t]) for t in j],file=h)
  np.savez(D/f'{k}pose.npz',**data)

