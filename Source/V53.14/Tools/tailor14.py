"""Build the panels from the posed body's real triangles. All lengths in mm."""
from pathlib import Path
import numpy as np,sys
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from scipy.sparse import csgraph,coo_matrix
R=Path(__file__).resolve().parents[1];D=np.load(R/'Temp/base.npz')
v=D['Dressp'].astype(float);t=D['Dresst'];b=D['0972p'].astype(float);bt=D['0972t'];bn=D['0972n']
L=lambda x:np.linalg.norm(x,axis=-1)
def ease(x):
 q=np.clip(x,0,1);return q*q*(3-2*q)
def edge(f):
 e=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
 _,idx,c=np.unique(np.sort(e,1),axis=0,return_index=True,return_counts=True)
 assert not (c>2).any()
 return e[idx[c==1]]
def loops(f):
 e=edge(f);a=dict(e.tolist());ans=[]
 assert len(a)==len(e) and set(a.values())==set(a),[i for i in a if i not in a.values()]
 while a:
  j=next(iter(a));loop=[]
  while j in a:loop.append(j);j=a.pop(j)
  assert j==loop[0]
  ans.append(np.array(loop))
 return ans
def field(p):
 x,y,z=p.T;x=abs(x)
 # Tangency at the bottom of the armhole. Radii trace the two halter curves.
 knots=[1246,1251,1262,1277,1296,1318,1336,1350,1368,1382,1395,1410,1440]
 def tab(w):return PchipInterpolator(knots,w)(np.clip(z,1246,1440))
 front=tab([-26,-43,-61,-79,-86,-78,-65,-54,-42,-35,-24,-20,-19])
 back=tab([-26,-1,24,39,56,62,63,61,58,54,43,37,35])
 q=abs(y-(front+back)/2)-(back-front)/2
 q=np.where(z<1251,((y+26)*.255)**2+1246-z,q)
 cap=tab([111,110,106,103,96,80,61,50,43,40,39,43,44])
 limit=tab([75,75,75,75,70,63,49,40,34,32,35,45,45])
 # limit and cap cut off the arm while keeping the shoulder strap.
 side=np.minimum(q,110-x)
 side=np.where(z<1246,np.minimum(1246-z+(y+26)**2*.065,110-x),side)
 frontw=tab([110,110,107,104,96,74,60,50,43,40,39,40,42])
 backw=tab([110,110,106,100,86,64,48,39,36,36,38,41,42])
 # transition once from the hollow underarm into the two shoulder straps
 w=frontw+(backw-frontw)*ease((y+34)/68)
 mix=ease((z-1286)/32)
 side=(1-mix)*np.maximum(side,limit-x)+mix*(w-x)
 side=np.minimum(side,109-x)
 # hold the original low-front high-back neckline
 u=np.clip((y+22)/61,0,1)
 neck=1422.25+7.9*ease(u)-z
 return np.minimum(np.minimum(side,neck),z-1161)
def cut():
 # split only near curved openings to keep interior skin topology exact
 pts=[];faces=[];lookup={}
 def vertex(ind,wt):
  w=tuple(sorted((int(j),round(float(a),7))for j,a in zip(ind,wt) if a>1.e-7))
  if w not in lookup:lookup[w]=len(pts);pts.append(w)
  return lookup[w]
 m=field(b)
 sel=(b[bt,2].max(1)>1144)&(abs(b[bt,0]).min(1)<137)
 ix=np.eye(3)
 # Cut within original skin triangles, with shared points on every intersected edge.
 # Conforming sampling in an edge strip: triangles outside the band match split edges.
 selected=bt[sel & (m[bt].max(1)>-35)]
 score=np.where((m[selected].min(1)<22)&(m[selected].max(1)>-35)&(b[selected,2].min(1)>1160),1,0)
 marked=set()
 for i,j,k in selected[score==1]:
  for e in [(i,j),(j,k),(k,i)]:marked.add(tuple(sorted(e)))
 tris=[]
 for tr in selected:
  ids=[tuple(sorted((tr[i],tr[(i+1)%3]))) in marked for i in range(3)]
  if not any(ids):
   if m[tr].min()>22:continue
   tris.append((tr,ix));continue
  for j in range(3):
   k=(j+1)%3;mid=(ix[j]+ix[k])/2
   if ids[j]:tris.extend([(tr,np.array([ix[j],mid,[1/3]*3])),(tr,np.array([mid,ix[k],[1/3]*3]))])
   else:tris.append((tr,np.array([ix[j],ix[k],[1/3]*3])))
 # replace preinserted triangles whose boundary is refined
 faces=[];lookup.clear();pts.clear()
 for tr in bt[sel & (m[bt].min(1)>22)]:
  if not any(tuple(sorted((tr[i],tr[(i+1)%3])))in marked for i in range(3)):
   faces.append([vertex(tr,q)for q in ix])
 wts=np.array([s[1]for s in tris]);orig=np.array([s[0]for s in tris])
 h=field((wts@b[orig]).reshape(-1,3)).reshape(-1,3)
 for i in np.where(h.max(1)>=0)[0]:
  poly=[];w=wts[i];x=h[i];tr=orig[i]
  for j in range(3):
   r=(j+1)%3
   if x[j]>=0:poly.append(vertex(tr,w[j]))
   if (x[j]>=0)!=(x[r]>=0):
    fac=x[j]/(x[j]-x[r]);fac=0 if fac<.012 else 1 if fac>.988 else fac
    poly.append(vertex(tr,w[j]*(1-fac)+w[r]*fac))
  poly=list(dict.fromkeys(poly))
  for a in range(1,len(poly)-1):faces.append([poly[0],poly[a],poly[a+1]])
 f=np.array(faces);e= np.vstack((f[:,[0,1]],f[:,[1,2]]))
 n,l=csgraph.connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(pts),)*2),directed=False)
 keep=l[f[:,0]]==np.argmax(np.bincount(l));idx,q=np.unique(f[keep],return_inverse=True)
 f=q.reshape(-1,3);si=np.zeros((len(idx),3),int);sw=np.zeros((len(idx),3))
 for i,j in enumerate(idx):
  for k,(a,c) in enumerate(pts[j]):si[i,k]=a;sw[i,k]=c
 sw/=sw.sum(1,keepdims=True)
 return f,si,sw
def orient(p,ix):
 x,y,z=p[ix].T
 a=np.arctan2(x,-y-46);ix=ix if np.mean(np.diff(np.unwrap(a)))>0 else ix[::-1]
 return np.roll(ix,-np.argmin(abs(np.arctan2(p[ix,0],-p[ix,1]-46))))
def zipper(p,q):
 # preserve both boundaries; optimize each diagonal including the closure
 a,b=len(p),len(q);dp=np.full((a+1,b+1),1e10);dp[0,0]=0;par={}
 for i in range(a+1):
  for j in range(b+1):
   d=L(p[i%a]-q[j%b])
   if i==j==0:continue
   choices=[]
   if i:choices.append((dp[i-1,j],0))
   if j:choices.append((dp[i,j-1],1))
   d0,ij=min(choices);dp[i,j]=d0+d*d;par[i,j]=ij
 out=[];i=a;j=b
 while i+j:
  if par[i,j]==0:out.append([i-1,i%a,a+j%b]);i-=1
  else:out.append([i%a,a+j%b,a+j-1]);j-=1
 return np.array(out)
def make():
 upper,si,sw=cut()
 ref=(b[si]*sw[:,:,None]).sum(1);nor=(bn[si]*sw[:,:,None]).sum(1)
 rim=loops(upper)
 for a in rim:print('rim',len(a),ref[a].min(0).round(),ref[a].max(0).round())
 bottom=next(i for i in rim if ref[i,2].max()<1168)
 holes=np.concatenate([i for i in rim if ref[i,2].min()>1200])
 dist=cKDTree(ref[holes]).query(ref)[0]
 x,y,z=ref.T
 gap=.026+.574*ease(dist/9.5)+.17*ease((1165-z)/17)+1.15*ease((z-1400)/20)*ease(dist/6)
 gap+=.08*np.exp(-((dist-5.5)/1.6)**2)
 p=ref+nor*gap[:,None]
 # Let a narrow textile span cross the deep concavity.
 ditch=(abs(p[:,0])<8.55)&(p[:,1]<-73)&(p[:,2]>1234)&(p[:,2]<1306)
 upper=upper[~ditch[upper].any(1)]
 ring=next(i for i in loops(upper) if len(i)<45)
 ring=np.roll(ring,-np.argmin(p[ring,2]))
 assert len(ring)%2==0
 a=ring[:len(ring)//2+1];bb=ring[::-1][:len(a)-2]
 assert np.max(abs(p[a[1:-1],2]-p[bb,2]))<1
 add=[[a[0],bb[0],a[1]]]
 for j in range(len(bb)-1):add.extend([[a[j+1],bb[j],bb[j+1]],[a[j+1],bb[j+1],a[j+2]]])
 add.append([a[-2],bb[-1],a[-1]])
 upper=np.vstack((upper,add));sel,ii=np.unique(upper,return_inverse=True);upper=ii.reshape(-1,3)
 bottom=np.searchsorted(sel,bottom)
 p,si,sw,gap,dist,ref=[q[sel]for q in (p,si,sw,gap,dist,ref)]
 x,y,z=ref.T
 # original drape below the waist
 take=v[t,2].max(1)<=1151
 oi,lo=np.unique(t[take],return_inverse=True);lo=lo.reshape(-1,3);old=v[oi]
 low=next(i for i in loops(lo) if old[i,2].min()>1120)
 print('base',len(oi),len(low),len(bottom))
 low=orient(old,low);hi=orient(p,bottom)
 ix=np.r_[low+len(p),hi];join=ix[zipper(old[low],p[hi])]
 allp=np.vstack([p,old]);allf=np.vstack([upper,lo+len(p),join])
 uv=np.c_[np.arctan2(x,-y-30)/6.2831853+.5,(z-750)/690][upper];wr=np.ptp(uv[:,:,0],1)>.5;uv[wr,:,0]+=(uv[wr,:,0]<.5)
 j=allp[join];ju=np.stack([np.arctan2(j[:,:,0],-j[:,:,1]-46)/np.pi/2+.5,(j[:,:,2]-750)/690],-1);wr=np.ptp(ju[:,:,0],1)>.5;ju[wr,:,0]+=(ju[wr,:,0]<.5)
 UV=np.vstack((uv,D['Panel'][take],ju))
 print('mesh',allp.shape,allf.shape,'boundary',list(map(len,loops(allf))))
 np.savez(R/'Tools/dress14.npz',si=si,sw=sw,oi=oi,base=allp,f=allf,uv=UV,cut=np.vstack([uv,D['Cut'][take],ju]),gap=gap,ref=ref,rim=dist,join=join,nu=len(upper),nl=len(lo))
if __name__=='__main__':make()
