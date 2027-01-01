"""Rebuild the halter dress from three sources. Units mm internally. Python 3 + NumPy."""
from pathlib import Path
import numpy as np,json,hashlib
from collections import Counter
D=Path(__file__).resolve().parent
R=D.parents[1]
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
fit=R/'V52/Fit/fit-V52.npz';tri=R/'V51.1/Temp/tri.npz'
assert sha(fit)=='58958e711ee40ac50161d58f7547e4dcf3257431efa4e069a43b2c9a30999894'
P={int(k[-4:]):q.astype(float)*1000 for k,q in dict(np.load(fit)).items()}
F={int(k):q for k,q in dict(np.load(tri)).items()if k.isnumeric()}
def merge(p,f):
 # exact welding, including UV-split seams
 v,k,inv=np.unique(p,axis=0,return_index=True,return_inverse=True)
 return v,k,inv.ravel()[f]
def reduce(p,f):
 k,r=np.unique(f,return_inverse=True)
 return p[k],r.reshape(-1,3),k
def edges(f):
 a,b=f.ravel(),np.roll(f,-1,axis=1).ravel(); c=Counter(zip(a,b))
 return np.array([(x,y)for x,y in zip(a,b)if c[y,x]==0])
def rings(f):
 e=edges(f)
 assert np.unique(e[:,0]).size==len(e)
 nxt=dict(e.tolist());loops=[]
 while nxt:
  s=next(iter(nxt));ls=[s]
  while (t:=nxt.pop(ls[-1]))!=s:ls.append(t)
  loops.append(np.array(ls))
 return loops

def rad(p):
 x,y=p[:,0],p[:,1]+20.
 return np.arctan2(x,-y),np.hypot(x,y)
def smooth(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
v,k,g=merge(P[946],F[946])
# Preserve folded edge of bottom hem. Stop the inside facing before the old irregular return.
g=g[v[g,2].max(1)<1166]
bot=g[v[g,2].max(1)<1030]
outer,inner=sorted(rings(bot),key=len,reverse=True)
upper=g[v[g,2].max(1)>1030];upper=upper[~np.isin(upper,inner).any(1)]
def ix(i):return int(np.where(k==i)[0][0])
def original(*a):return [ix(i)for i in a]
def strip(fs,j):
 match=(np.sort(fs,axis=1)==np.sort(j)[None,:]).all(1)
 assert match.sum()==1
 return fs[~match]
# Remove the non-manifold bridge and retriangulate the three small fold vents.
upper=strip(upper,original(1348,1350,1358))
upper=strip(upper,original(1363,1358,1351))
fix=[original(1350,1358,1351)]
for loop in rings(np.vstack([upper,fix])):
 if len(loop)==6:root=ix(566)
 elif len(loop)==4:root=ix(1223)
 else:continue
 loop=np.roll(loop,-np.where(loop==root)[0][0])
 fix.extend([root,b,a] for a,b in zip(loop[1:-1],loop[2:]))
skirt=np.vstack([bot,upper,fix])
assert sorted(map(len,rings(skirt)))==[31,93]
waist=next(z for z in rings(skirt)if len(z)==31)
waist=waist[::-1]
waist=np.roll(waist,-np.argmin(np.abs(rad(v[waist])[0])))
wta,wtr=rad(v[waist]);wtz=v[waist,2]
# Keep the true armholes, shoulder openings and neck seam, discard the tucked-in lower tube.
t=P[975].copy()
start=896
bod=F[975][(F[975]>=start).all(1)]
ang,r=rad(t);z=t[:,2]
target=np.interp(ang,wta,wtr,period=2*np.pi)
zz=np.interp(ang,wta,wtz,period=2*np.pi)
front=smooth(np.abs(ang),1.15,.48)
# Room for the natural fall of the fabric under the bust, taper into the waist and back.
rise=10.9*front*smooth(z,1264,1205)
r+=rise
mix=smooth(z,1207,1160)
r=(1-mix)*r+mix*(target+1.35)
t[:,:2]=np.stack([r*np.sin(ang),-r*np.cos(ang)-20],1)
t[z>=1264]=P[975][z>=1264]
t[start:start+64,2]+=6.2
# Zipper triangulation using circumferential arc angles.
A=np.r_[wta,wta[0]+2*np.pi];B=np.r_[ang[start:start+64],ang[start]+2*np.pi]
A=np.unwrap(A);B=np.unwrap(B)
assert np.all(np.diff(A)>0) and np.all(np.diff(B)>0)
seam=[]
offset=len(v)
lo=np.r_[waist,waist[0]];hi=np.r_[np.arange(64),0]+offset+start
a=b=0
while a<31 or b<64:
 if b>=64 or (a<31 and A[a+1]+A[a]<B[b+1]+B[b]):
  seam.append([lo[a],lo[a+1],hi[b]]);a+=1
 else:
  seam.append([lo[a],hi[b+1],hi[b]]);b+=1
# Sew halter to bodice. Close the former decorative keyhole in the collar.
neck=P[947].copy()
nf=strip(F[947],[122,126,127])
nv,nk,ng=merge(neck,nf)
hole=next(z for z in rings(ng) if len(z)==8)
mid=nv[hole].mean(0);mid[1]-=2.0
fill=np.array([[b,a,len(nv)]for a,b in zip(hole,np.roll(hole,-1))])
nv=np.vstack([nv,mid])
allp=np.vstack([v,t,nv])
allf=np.vstack([skirt,bod+offset,seam,np.vstack([ng,fill])+offset+len(t)])
p,source,f=merge(allp,allf)
p,f,j=reduce(p,f)
source=source[j]
# Accommodate the two ribbon bases behind waist and the folded collar at clavicles.
theta,radial=rad(p);x,y,h=p.T
tuck=8.75*np.exp(-((np.abs(np.degrees(theta))-133)/15)**2-((h-1088)/27)**2)
p[:,:2]-=np.stack([np.sin(theta),-np.cos(theta)],1)*tuck[:,None]
side=4.9*np.exp(-((np.abs(x)-69)/21)**2-((h-1339)/17)**2)*smooth(-y,36,64)
center=-2.8*np.exp(-(x/16)**2-((h-1347)/12)**2)*smooth(-y,40,65)
p[:,1]+=side+center

# Fair the discontinuity where front collar and armhole join.
rr=rings(f)
right,left=rr[1],rr[2]
assert right[1]==2303 and left[26]==1053
f=np.vstack([f,right[[0,2,1]],left[[25,27,26]]]).astype('i')
# Smooth both clavicle curves, keeping the tucked underside of the collar.
for i,value in [(2487,78.8),(2486,73.2),(2458,70.4),(2432,68.5),(2442,70.1),(2352,63.4),(2253,57.4),
               (941,78.8),(1017,72.0),(962,71.0),(961,70.1),(982,68.5),(976,70.1),(1029,63.4),(1080,57.4),
               (1143,49.1),(1129,48.85),(1187,41.3),(1236,37.1),(2126,49.9),(2067,41.3),(2007,37.1)]:
 p[i,0]=np.sign(p[i,0])*value
# Reduce the two old front anchors and ease the central vertical fold.
for i,value in [(1362,-119.4),(1744,-120.3),(1572,-122.0),(1665,-121.8),(1469,-121.5),(1791,-121.2),(1355,-121.0),(1632,-111.4),(1683,-108.4),(1518,-108.5)]:
 p[i,1]=value

p[[2432,982],1]-=4.1

wmap=np.array([np.where(source==a)[0][0]for a in waist])
loops=rings(f)
print("Loops",[(len(i),p[i,2].min().round(1),p[i,2].max().round(1))for i in loops])
edges_count=Counter(map(tuple,np.sort(np.c_[f.ravel(),np.roll(f,-1,axis=1).ravel()],axis=1)))
print('Edge multiplicity',Counter(edges_count.values()))
assert max(edges_count.values())==2
assert len(loops)==4
assert len(p)-len(edges_count)+len(f)==-2
# Periodic UV normalized along height; unpack the rear wrap in the shader if needed.
theta,_=rad(p);u=(theta+np.pi)/(2*np.pi)
uv=np.stack([u,(p[:,2]-772)/645],1)
path=D/'white.npz'
np.savez_compressed(path,Dress_p=(p*.001).astype('<f4'),Dress_f=f.astype('<i4'),Dress_uv=uv.astype('<f4'))
np.savez_compressed(D/'seams.npz',waist=wmap.astype('i'),**{'rim'+str(j):loop.astype('i')for j,loop in enumerate(loops)})
rep=dict(input=sha(fit),triangles_input=sha(tri),output=sha(path),vertices=len(p),triangles=len(f),edges=len(edges_count),chi=len(p)-len(edges_count)+len(f),waist=len(waist),rim_lengths=list(map(len,loops)),min_z_mm=p[:,2].min(),max_z_mm=p[:,2].max())
(D/'dress.json').write_text(json.dumps(rep,indent=2),'utf8')
print(rep)
# Vertex provenance after welding. A value of -1 marks only the new keyhole centre.
orig=np.full(len(p),-1,'i');sid=np.full(len(p),947,'i')
sk=source<offset;tb=(source>=offset)&(source<offset+len(t));nk_count=offset+len(t)
nc=(source>=nk_count)&(source<nk_count+len(nk))
orig[sk]=k[source[sk]];sid[sk]=946
orig[tb]=source[tb]-offset;sid[tb]=975
orig[nc]=nk[source[nc]-nk_count]
assert (orig<0).sum()==1
src_xyz=np.zeros_like(p)
for n in [946,947,975]:
 j=(sid==n)&(orig>=0);src_xyz[j]=P[n][orig[j]]
src_xyz[orig<0]=neck[nk[hole]].mean(0)
delta=p-src_xyz
np.savez_compressed(D/'origin.npz',source=sid,vertex=orig,offset_mm=delta.astype('f'),new_centre_ids=nk[hole].astype('i'))
print({i:int((sid==i).sum())for i in (946,975,947)},'center idx',np.where(orig==-1)[0],'delta max',np.linalg.norm(delta,axis=1).max())

