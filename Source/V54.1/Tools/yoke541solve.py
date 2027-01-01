from pathlib import Path
import numpy as np,sys
R=Path(__file__).resolve().parents[1];P=R.parent/'V53.14'
sys.path.append(str(P/'Tools'))
from tailor14 import loops,field,b,bn,bt,L,ease,cKDTree,PchipInterpolator

A=R.parent/'V53.16'
d=np.load(P/'Tools/dress14.npz');origD=np.load(A/'Tools/inner16.npz');p=origD['base'];f=np.vstack((d['f'],origD['ff']));si=origD['si'];sw=origD['sw'];g=origD['gap'];n0=len(p)
rims=np.concatenate([a for a in loops(f) if p[a,2].min()>1200 and len(a)>145])
key=lambda ind,wt:tuple(sorted((int(j),round(float(a),7)) for j,a in zip(ind,wt) if a>1.e-7))
orig={key(si[i],sw[i]):int(i) for i in rims}
orig.update({key(d['si'][i],d['sw'][i]):int(i) for i in rims if i<len(d['sw'])})
from scipy.spatial import cKDTree
oldtree=cKDTree((b[si[rims]]*sw[rims,:,None]).sum(1))
r14=rims[rims<len(d['sw'])]
dsi=d['si'];dsw=d['sw']
oth=cKDTree((b[dsi[r14]]*dsw[r14,:,None]).sum(1))
def find(ids,w):
 k=key(ids,w)
 if k in orig:return True
 dst,idx=oth.query(w@b[ids])
 if dst<.0001:orig[k]=int(r14[idx]);return True
 dst,idx=oldtree.query(w@b[ids])
 if dst<.0001: orig[k]=int(rims[idx]);return True
 return False
new={};pts=[];faces=[];rimset=set(rims.tolist())
def add(ids,w):
 k=key(ids,w)
 if k in orig:return orig[k]
 if k not in new:
  new[k]=len(p)+len(pts);pts.append(k)
 return new[k]

def wider(p):
 x,y,z=p.T;x=abs(x)
 cap=PchipInterpolator([-96,-86,-73,-60,-46,-35,-24,-14,0,10,21,31,40,46,56,82],[1340,1330,1317,1299,1285,1278,1274,1270,1267,1266,1268,1271,1278,1282,1282,1282])
 def smoothmin(a,b,rad):
  return np.minimum(a,b)-rad*.25*np.maximum(1-abs(a-b)/rad,0)**2
 return np.minimum.reduce([smoothmin(cap(y)-z,1318-z+.25*(y+68),21),99.8-x,x-70])
m=field(b)
select=bt[(b[bt,2].max(1)>1245)&(b[bt,2].min(1)>1180)&(abs(b[bt,0]).min(1)<113)&(m[bt].max(1)>-50)&(m[bt].min(1)<22)]
ix=np.eye(3)
ws=[]
for j in range(3):
 a,mid=ix[j],(ix[j]+ix[(j+1)%3])/2
 ws.extend([[a,mid,[1/3]*3],[mid,ix[(j+1)%3],[1/3]*3]])
ws=np.array(ws)
a=np.repeat(select,len(ws),axis=0);wts=np.tile(ws,(len(select),1,1));x=wts@b[a]
h=field(x.reshape(-1,3)).reshape(-1,3)
envelope=wider(x.reshape(-1,3)).reshape(-1,3)
for j in np.flatnonzero((h.min(1)<0)&(envelope.max(1)>-1)):
 ind=a[j];weights=wts[j];poly=[]
 for k in range(3):
  l=(k+1)%3
  if h[j,k]<0:poly.append(weights[k])
  if (h[j,k]<0)!=(h[j,l]<0):
   fac=h[j,k]/(h[j,k]-h[j,l]);fac=0 if fac<.012 else 1 if fac>.988 else fac
   poly.append(weights[k]*(1-fac)+weights[l]*fac)
 poly=np.unique(poly,return_index=True,axis=0)[1];tr=[]
 # resample from the first clipped polygon
 if len(poly)<3:continue
 for k in range(3):
  l=(k+1)%3
  if h[j,k]<0:tr.append(weights[k])
  if (h[j,k]<0)!=(h[j,l]<0):
   fac=h[j,k]/(h[j,k]-h[j,l]);fac=0 if fac<.012 else 1 if fac>.988 else fac
   tr.append(weights[k]*(1-fac)+weights[l]*fac)
 q=np.array(tr)[np.sort(poly)];pos=q@b[ind]
 val=wider(pos)
 if max(val)<=0:continue
 ids=[find(ind,v)for v in q]

 out=[]
 for k in range(len(q)):
  l=(k+1)%len(q)
  if val[k]>=0:out.append(add(ind,q[k]))
  if (val[k]>=0)!=(val[l]>=0):
   fac=val[k]/(val[k]-val[l])
   if ids[k] and ids[l]:fac=0 if val[k]<0 else 1
   else:fac=0 if fac<.024 else 1 if fac>.976 else fac
   out.append(add(ind,q[k]*(1-fac)+q[l]*fac))
 out=list(dict.fromkeys(out))
 for k in range(1,len(out)-1):faces.append([out[0],out[k],out[k+1]])
faces=np.asarray(faces)
unique=np.unique(faces[faces>=n0]);faces[faces>=n0]=n0+np.searchsorted(unique,faces[faces>=n0]);pts=[pts[z-n0] for z in unique]
for v in pts:assert len(v)<=3
off=len(p)-len(si)
si=np.vstack([si,np.zeros((off+len(pts),3),int)])
sw=np.vstack([sw,np.zeros((off+len(pts),3))])
g=np.r_[g,np.zeros(off+len(pts))]
p=np.vstack([p,np.zeros((len(pts),3))])

for j,v in enumerate(pts,n0):
 for k,(i,a)in enumerate(v):si[j,k]=i;sw[j,k]=a
 sw[j]/=sw[j].sum()
f=np.vstack((f,faces))
ref=(b[si]*sw[:,:,None]).sum(1);nor=(bn[si]*sw[:,:,None]).sum(1)
called=loops(f)
for q in called:print(len(q),ref[q].min(0),ref[q].max(0),q if len(q)<20 else '')
print(len(p),len(faces))
assert len(called)==4
assert (si[faces].max()<len(b))
arr=[q for q in called if len(q)>200]
ring=np.concatenate(arr);inn=np.concatenate([np.roll(a,1) for a in arr]);ip=np.concatenate([np.roll(a,-1) for a in arr])
return_old=np.setdiff1d(np.intersect1d(faces,rims),ring)
print('returned',len(return_old));sw[return_old]=d['sw'][return_old]
ref=(b[si]*sw[:,:,None]).sum(1);nor=(bn[si]*sw[:,:,None]).sum(1)
dd=cKDTree(ref[ring]).query(ref)[0]

allowed=np.r_[return_old,np.arange(n0,len(p))]
area=allowed
g[area]=.026+.574*ease(dd[area]/9.5)+.08*np.exp(-((dd[area]-5.5)/1.6)**2)
g[ring]=.026
high=allowed
p[high]=ref[high]+nor[high]*g[high,None]
def face_norm(p,f):
 a,b,c=p[f].transpose(1,0,2);return np.cross(b-a,c-a)
norad=face_norm(p,faces)
flip=(norad*nor[faces].mean(1)).sum(1)<0
print('flips',flip.sum(),L(norad).min(),len(np.unique(f)),len(p))

for a in np.flatnonzero(flip|(L(norad)<.0001)):
 ii=a+len(np.arange(18593));tri=f[ii]
 j=np.argmax(L(p[tri]-p[np.roll(tri,-1)]))
 x,y,z=np.roll(tri,-j)
 jj,=np.where((np.isin(f,[x,y]).sum(1)==2)&(np.arange(len(f))!=ii))[0]
 w0,=f[jj][~np.isin(f[jj],[x,y])]
 assert jj>=len(np.arange(18593))
 f[ii]=[x,w0,z];f[jj]=[w0,y,z]
faces=f[len(np.arange(18593)):]
r=face_norm(p,faces);assert ((r*nor[faces].mean(1)).sum(1)>.0001).all()
loops(f)
F=f[np.isin(f,ring).any(1)]
def normal(q):return face_norm(q,F)
base=normal(p);n0=base/L(base)[:,None];area0=L(base)
i=ring;D=b[si]+g[:,None,None]*bn[si];cur=p.copy();w=sw.copy()
U=(D[i,1:]-D[i,:1])*(sw[i,1:,None]>0)
V=np.linalg.pinv(U, rcond=1.e-6)
for step in range(45):
 t=cur[i];a=cur[ip]-t;b=cur[inn]-t
 delta=.72*(a*L(b)[:,None]+b*L(a)[:,None])/np.maximum((L(a)+L(b))[:,None],1e-6)
 dx=np.einsum('ni,nij->nj',delta,V)
 dw=np.c_[-dx.sum(1),dx]
 q=w[i]+dw
 total=q-sw[i]
 dis=L(np.sum(D[i]*total[:,:,None],1))
 bound=np.where(total<0,sw[i]*.64/np.maximum(1e-12,-total),1)
 dis[~np.isin(i,np.r_[np.arange(9661,len(p)),np.intersect1d(rims,faces)])]=1e12;step=np.minimum(np.minimum(1,1.2/np.maximum(dis,1e-7)),bound.min(1))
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

def stats(v):
 t=v[i];a=v[ip]-t;bb=t-v[inn]
 an=np.degrees(np.arccos(np.clip((a*bb).sum(1)/L(a)/L(bb),-1,1)))
 pts=i[an>25]
 print('sharp',len(pts),np.percentile(an,[50,90,95,99,100]),pts[:8])
stats(p);stats(cur)
q=cur[faces];uv=np.stack([np.arctan2(q[:,:,0],-q[:,:,1]-30)/6.2831853+.5,(q[:,:,2]-750)/690],-1)
wr=np.ptp(uv[:,:,0],1)>.5;uv[wr,:,0]+=(uv[wr,:,0]<.5)
np.savez(R/'Tools/yoke541.npz',si=si,sw=w,gap=g,base=cur,ff=faces,uv=uv,rims=ring)
