import bpy,numpy as np,sys,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path(__file__).resolve().parent;V=R.parent
a=np.load(R/'raw.npz');s=np.load(V/'Temp/S1.npz');q=a['q'];G=a['G'];N=len(q)
x=np.vstack([q,q*[-1,1,1]]);F=a['top'];rim=np.tile(a['rim'],2)
lab=s['ids'][s['part']];p=s['v'][0].astype(float);faces=s['f']
def part(k):
 sel=lab==k
 return p[sel],np.cumsum(sel)[faces[sel[faces[:,0]]]]-1
def tree(z,t):
 return BVHTree.FromPolygons(z.tolist(),t.tolist(),all_triangles=True)
v,f=part('0972');T=tree(x,F)
gar={k:tree(*part(k))for k in ('Dress','0937','0938','0939','0940','0973','0959','0960')}
def test(u,t,more=False):
 b=tree(u,t)
 pairs={k:b.overlap(y)for k,y in gar.items()}
 intr=np.array(b.overlap(b),dtype=int).reshape(-1,2)
 intr=intr[intr[:,0]<intr[:,1]];inter=intr[(t[intr[:,0],:,None]!=t[intr[:,1],None,:]).all((1,2))]
 pairs['self']=inter
 return {k:len(w)for k,w in pairs.items()},pairs
def norm(z):return np.linalg.norm(z,axis=-1)
def unit(z):return z/np.maximum(1e-8,norm(z)[:,None])
def normals(u,t):
 n=unit(np.cross(u[t[:,1]]-u[t[:,0]],u[t[:,2]]-u[t[:,0]]))
 out=np.zeros_like(u)
 for e in t.T:np.add.at(out,e,n)
 return unit(out)
def sm(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
A,pA=test(v,f);B,pB=test(q,G);print(A,B,flush=True)
nv=normals(v,f);u=abs(v[:,0]);zz=v[:,2]
W=np.zeros(len(v));dist=np.zeros(len(v));src=np.full(len(v),-1);score=np.zeros(len(v))
for i,(r,n)in enumerate(zip(v,nv)):
 if r[2]>1429 or r[2]<350:continue
 finger=abs(r[0])>370 and r[2]<975
 leg=r[2]<950 and abs(r[0])<200
 upper=abs(r[0])<150 and r[2]>1150
 limit=4 if finger else 25 if leg else 26 if upper else 17
 candidates=[]
 for sg in [1,-1]:
  h,normal,ti,d=T.ray_cast(r.tolist(),(n*sg).tolist(),limit)
  if h is None:continue
  dot=n@np.array(normal)
  if dot<.28:continue
  t=F[ti]
  if (t[0]>=N)and r[2]>781:continue
  pw=x[t];ba=np.array(h)-pw[0];E=pw[1:]-pw[0]
  C=np.linalg.lstsq(E.T,ba,rcond=None)[0]
  edge=np.r_[1-C.sum(),C]@np.minimum(rim[t],80)
  width=3.8 if finger else 12 if leg else 15.0
  w=sm(edge/width)*sm((dot-.27)/.42)*sm((limit-d)/(.42*limit))
  candidates.append((d/(.4+w),sg*d,w,ti))
 if not candidates:continue
 _,d,w,ti=min(candidates)
 src[i]=ti;dist[i]=d;W[i]=w
E=np.unique(np.sort(np.column_stack([f.ravel(),np.roll(f,1,axis=1).ravel()]),axis=1),axis=0)
E=np.vstack((E,E[:,::-1]));i,j=E.T
weight=1/np.maximum(.5,norm(v[i]-v[j]))
def avg(a):return np.bincount(i,a[j]*weight,minlength=len(v))/np.bincount(i,weight,minlength=len(v))
# A regularized normal displacement with local limits, leaving the uncovered skin in place.
cap=np.where(u>370,1.6,np.where(zz<900,5.,np.where((u<110)&(zz>1160)&(v[:,1]<-32),7.,4.5)))
coeff=W.copy();coeff*=sm((zz-365)/35)*sm((1424-zz)/21)
# Keep the S1 neck, lateral shoulder apex and skirt support. Blend leg above the sock.
coeff*=1-.84*sm((u-83)/31)*sm((181-u)/38)*sm((zz-1298)/47)
coeff*=1-.86*sm((zz-716)/39)*sm((965-zz)/43)*sm((228-u)/48)
coeff*=1-.50*sm((u-192)/48)*sm((361-u)/42)*sm((zz-1010)/52)
partial=sm((189-u)/57)*sm((zz-968)/40)*sm((1398-zz)/56)
coeff*=1-.56*partial
b=cap*np.tanh(dist/cap)*coeff
d=b.copy()
for j0 in range(11):
 d=(.16+.35*W)*b+(1.-.16-.35*W)*avg(d)
d*=sm((zz-350)/26)*sm((1436-zz)/22)
# Limit high local gradients, keeping the underlying S1 mesh.
dv=nv*d[:,None]
amt=sm((210-u)/62)*sm((zz-730)/210)*sm((1435-zz)/35)
for step in range(38):
 smooth=np.stack([avg(d0) for d0 in dv.T],1)
 dv+=.89*amt[:,None]*(smooth-dv)
dv*=sm((1436-zz)/28)[:,None]
cut=np.ones(len(v))
for it in range(34):
 new=v+dv*cut[:,None]
 C,pc=test(new,f)
 bad=[]
 for k,z in pc.items():
  if not len(z):continue
  diff=set(map(tuple,z))-set(map(tuple,pA[k]))
  if diff:bad.extend([p0 for p0,_ in diff]);bad.extend([p1 for _,p1 in diff] if k=='self' else [])
 ref=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 alt=np.cross(new[f[:,1]]-new[f[:,0]],new[f[:,2]]-new[f[:,0]])
 bad.extend(np.flatnonzero((ref*alt).sum(1)<.42*(ref*ref).sum(1)).tolist())
 if not bad:break
 o=np.unique(f[np.array(bad)].ravel());cut[o]*=.43
 cut[cut<.015]=0
 for j0 in range(3):cut=np.minimum(cut,.92*avg(cut)+.08)
print('fit',it,C,'remaining',len(bad),flush=True)
assert not bad
delta=norm(new-v)
regions={'shoulder':(zz>1290)&(zz<1400)&(u>47)&(u<180),'forearm':(u>251)&(u<400)&(zz>1002),'abdomen':(zz>1010)&(zz<1170)&(u<120),'upper':(zz>1180)&(zz<1350)&(u<107),'knee':(zz>410)&(zz<700),'hand':(zz<970)&(u>360)}
rep={}
for k,h in regions.items():
 mask=h&(W>.45);rep[k]=[int(h.sum()),int(mask.sum()),round(float(np.mean(abs(dist[mask]))),2),round(float(np.mean(abs(dist[mask]-(dv[mask]*nv[mask]).sum(1)*cut[mask]))),2),round(float(delta[h].max()),2)]
old=json.loads((R/'audit.json').read_bytes())
mp=dict(X2=old['X2'],adapt_mm=old['adapt_mm'],A=A,B=B,C=C,F0=len(a['F']),N0=N,F1=len(G),N1=len(np.unique(G)),max_mm=float(delta.max()),vdelta02=int((delta>.2).sum()),exposed=rep,rim=int(a['openedges']),refsha=str(a['rawsha']))
print(rep)
(R/'audit.json').write_text(json.dumps(mp,indent=1))
np.savez(R/'fit.npz',v=v,f=f,w=W,clamp=cut,src=src,new=new,dist=dist,delta=delta)
