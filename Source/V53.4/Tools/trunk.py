from shell import *
from scipy.spatial import Delaunay
from scipy.interpolate import RBFInterpolator
from scipy.spatial.distance import cdist
import shapely as sp
from shapely.geometry import Polygon
from shapely.validation import explain_validity
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def cd(uv,nodes,holes,spacing,seed=47):
 # Full boundary preservation; recover non-Delaunay rim edges by local flips.
 t=Polygon(uv[nodes],[uv[h]for h in holes]);assert t.is_valid,explain_validity(t)
 lo=np.array(t.bounds[:2]);hi=np.array(t.bounds[2:])
 dx=spacing;dy=spacing*.866025
 x,y=np.meshgrid(np.arange(lo[0],hi[0],dx),np.arange(lo[1],hi[1],dy))
 x[::2]+=dx*.5
 cand=np.c_[x.ravel(),y.ravel()];cand+=np.random.default_rng(seed).normal(0,.042*dx,cand.shape)
 cand=cand[sp.contains_xy(t,*cand.T)]
 cand=cand[sp.distance(t.boundary,sp.points(cand))>dx*.52]
 uv=np.vstack([uv,cand]);f=Delaunay(uv).simplices.copy()
 constraints=set(tuple(sorted((int(i),int(j))))for l in [nodes]+holes for i,j in zip(l,np.roll(l,-1)))
 for _ in range(120):
  pairs={}
  for ii,(a,b,c)in enumerate(f):
   for i,j,k in [(a,b,c),(b,c,a),(c,a,b)]:
    pairs.setdefault((min(i,j),max(i,j)),[]).append((ii,k))
  missing=constraints-pairs.keys()
  if not missing:break
  E=np.array(list(pairs));s,h=uv[E].transpose(1,0,2)
  fixed=False
  for a,b in sorted(missing):
   u,v=uv[[a,b]]
   def inside(A,B,C,D):return cross(B-A,C-A)*cross(B-A,D-A)<-1e-8
   mask=inside(u,v,s,h)&inside(s,h,u,v)
   for ei in np.flatnonzero(mask):
    i,j=E[ei];(ia,y),(ib,z)=pairs[(i,j)]
    if not inside(uv[y],uv[z],uv[i],uv[j]):continue
    f[ia]=[i,y,z];f[ib]=[j,z,y];fixed=True;break
   if fixed:break
  if not fixed:raise ValueError(str(missing))
 else:raise RuntimeError('rim')
 f=f[sp.contains_xy(t,*uv[f].mean(1).T)]
 p=uv[f];d=cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 f[d<0]=f[d<0,::-1]
 assert len(edges(f)[0])==len(constraints)
 return uv,f
def vnorm(v,f):
 a,b,c=v[f].transpose(1,0,2);n=unit(np.cross(b-a,c-a))
 v0=np.zeros_like(v)
 for i in f.T:np.add.at(v0,i,n)
 return unit(v0)
def build(q,G,spacing=1.):
 f,idx,mp=weld(q,G,9);L=loops(f)
 allp=list(q.copy());allf=[];parts=[]
 def add(t):
  i=len(allp);allp.extend(np.array(t));return np.arange(i,len(allp))
 def neighbours(u):
  return np.setdiff1d(np.unique(f[np.isin(f,u).any(1)]),u)
 def panel(rim,holes,uvfn,unfn,other,step,name,strength=1.0):
  faces=np.array(allf+G.tolist()) if False else f
  boundary=np.concatenate([rim]+holes);n=len(boundary)
  ho=[];start=len(rim)
  for h in holes:
   ho.append(np.arange(start,start+len(h)));start+=len(h)
  orig=np.array(allp)[boundary];uv,val=uvfn(orig)
  U,F=cd(uv,np.arange(len(rim)),ho,step*spacing)
  poly=Polygon(uv[:len(rim)],[uv[h]for h in ho])
  extra,exval=uvfn(other)
  xs=np.vstack([uv,extra]);ys=np.r_[val,exval]
  w=np.r_[np.full(len(uv),.11),np.full(len(extra),strength)]
  h=RBFInterpolator(xs,ys,smoothing=w,kernel='thin_plate_spline')
  ii=U[n:];depth=h(ii)
  out=unfn(ii,depth)
  new=add(out);ids=np.r_[boundary,new]
  # Matching orientation across all boundaries, including the independent back patch.
  org=set(map(tuple,edges(f)[0]))
  T=ids[F];E=edges(T)[0]
  if sum((int(i),int(j))in org for i,j in E)>sum((int(j),int(i))in org for i,j in E):T=T[:,::-1]
  allf.extend(T.tolist());parts.append([name,len(new),len(F),int(new.min()),int(new.max())])
  return new,T
 # Acromion holes. Cylindrical charts run from the anterior clavicle to the scapular surface.
 for num in [3,13]:
  b=L[num]
  def project(t):
   v=t[:,1:]-[13,1351]
   return np.c_[t[:,0],48*np.arctan2(v[:,0],v[:,1])],lens(v)
  def unproject(u,r):
   a=u[:,1]/48
   return np.c_[u[:,0],13+r*np.sin(a),1351+r*np.cos(a)]
  ns=q[neighbours(b)]
  ns=ns[(ns[:,2]>1345)]
  new,T=panel(b,[],project,unproject,ns,5.25,'shoulder',5.)
 # Lateral chest. Intrinsic polar patch bounded above by the donor, below by the rib-cage transition.
 cut=np.array([[94,-46,1267],[95,-49,1254],[94,-53,1241],[92,-58,1231],[87,-67,1222],[81,-76,1217],[72,-88,1213],[61,-97,1212],[50,-104,1213],[37,-108,1215]],float)
 cuts=[]
 for sg,rim in [(1,L[0][np.r_[52:66,0:9]]),(-1,L[0][48:24:-1])]:
  c=add(cut*[sg,1,1]);cuts.append(c)
  C=np.array([51,-104,1266])
  def project(t):
   v=t*[sg,1,1]-C;d=lens(v)
   return 90*v[:,1:]/np.maximum((d+v[:,0])[:,None],.1),d
  def unproject(u,r):
   v=u/90;d=(v*v).sum(1)
   return (C+r[:,None]*np.c_[1.-d,2*v]/(1.+d[:,None]))*[sg,1,1]
  ns=q[neighbours(rim)];uv,rad=project(ns)
  ns=ns[(lens(uv)<180)&(rad<86)&(ns[:,0]*sg>1)&(ns[:,2]>1226)]
  guide=np.array([[66,-160,1253],[82,-154,1256],[96,-143,1259],[104,-128,1262],
    [106,-112,1266],[105,-93,1269],[101,-78,1272],[95,-65,1275],
    [69,-146,1290],[85,-132,1292],[91,-117,1296],[92,-100,1300],[89,-84,1304],
    [52,-131,1214.8],[75,-130,1220],[91,-124,1232],[99,-108,1237],
    [96,-87,1239],[49,-117,1214],[74,-109,1214],[84,-89,1219],[57,-151,1229],
    [60,-159,1265],[61,-153,1280]],float)*[sg,1,1]
  new,T=panel(np.r_[rim,c],[],project,unproject,np.vstack([ns,guide]),7.25,'lateral',16.)
 # Trunk: use a chart cut along the front center. The original eight-sided dorsal island remains intact.
 top=np.r_[L[0][50:52],L[0][52],cuts[0][::-1],L[0][8:26],cuts[1],L[0][48:51]]
 bottom=np.r_[L[26][22:],L[26][:23]]
 mid=add([[0,-111.9,1191],[0,-111.7,1179],[0,-110.8,1166],[0,-109.4,1154]])
 rim=np.r_[top,mid,bottom,mid[::-1]]
 back=L[4];M=80*np.pi
 def project(t):
  v=t[:,:2]+[0,44]
  uv=np.c_[80*np.arctan2(v[:,0],v[:,1]),t[:,2]]
  if len(t)==len(rim)+len(back):
   uv[0,0]=M;uv[len(top)-1:len(top)+len(mid)+1,0]=-M;uv[len(rim)-len(mid)-1:len(rim),0]=M
  return uv,lens(v)
 def unproject(u,r):
  a=u[:,0]/80
  return np.c_[r*np.sin(a),r*np.cos(a)-44,u[:,1]]
 ns=q[neighbours(np.r_[bottom,top[top<len(q)],back])]
 ns=ns[(ns[:,2]>1100)&(ns[:,2]<1289)&(ns[:,1]>-120)&(abs(ns[:,0])<117)]
 guides=[]
 # Thoracic side wall, rib margins, spinal channel and the descending obliques.
 for z,row in [(1160,[(0,17),(21,18),(40,14),(60,6),(79,-12),(88,-36),(86,-55),(77,-76),(58,-95),(36,-105),(18,-110)]),
 (1190,[(0,27),(22,28),(42,24),(65,14),(84,-4),(94,-28),(93,-49),(84,-72),(68,-91),(49,-104),(30,-110),(14,-112)]),
 (1215,[(0,38),(22,38),(45,34),(64,26),(82,12),(93,-6),(96,-30),(93,-51)]),
 (1240,[(95,-21),(96,-37)])]:
  for x,y in row:
   if x>0:
    for sg in [-1,1]:guides.append([sg*x,y,z])
 panel(rim,[back],project,unproject,np.vstack([ns,guides]),8.25,'torso',7.)
 return np.asarray(allp)[len(q):],np.array(allf),parts
def patch(q,G):return build(q,G)[:2]
if __name__=='__main__':
 v,t,h=build(q,G);print(h)
 p=np.vstack([q,v]);F=np.vstack([G,t])
 ff,idx,mp=weld(p,F,9);e,n,E=edges(ff)
 true=np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]])
 print('open',len(e),'nonmanifold',len(n),'duplicates',len(true)-len(np.unique(true,axis=0)))
 print('loops',list(map(len,loops(ff))))
 np.savez(ROOT/'Temp/chest.npz',v=v,t=t)
 (ROOT/'Temp/patch.json').write_text(json.dumps(h))
