"""An original continuous, ring-modelled body. Only the character's own wrists,
fingers, shoulder sections and thigh profiles are used. Millimetres during modelling."""
from inspect47 import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import diags
from scipy.spatial import cKDTree
from collections import defaultdict
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def unit(x):return x/np.maximum(1.e-10,np.linalg.norm(x,axis=-1,keepdims=True))
def wrap(a):return (a+np.pi)%(2*np.pi)-np.pi
def circ(n):return np.arange(n)*2*np.pi/n
def ring(n,z,cx,cy,rx,ry,a=0):
 t=circ(n)+a;return np.column_stack((cx+rx*np.sin(t),cy-ry*np.cos(t),np.full(n,z)))
def profile(k,z,n,xsign=0):
 p,f,*_=raw[k];pts=section(p,f,z)
 if xsign:pts=pts[pts[:,0]*xsign>0]
 mid=(pts.min(0)+pts.max(0))/2
 off=pts-mid;az=np.arctan2(off[:,0],-off[:,1])
 phase=circ(n)
 rad=gaussian_filter1d(np.interp(phase,az,np.linalg.norm(off,axis=1),period=2*np.pi),.69,mode='wrap')
 return mid+ring(n,0,0,0,1,1)*rad[:,None]
def zipper(A,B):
 # Transition from the regular forearm to its retained, uneven game hand border.
 a,b=len(A),len(B);i=j=0
 while i<a or j<b:
  t=(i+1)/a;r=(j+1)/b
  if min(t,r)<=1 and abs(t-r)<.5/max(a,b):
   yield [A[i%a],A[(i+1)%a],B[(j+1)%b],B[j%b]];i+=1;j+=1
  elif t<r:yield [A[i%a],A[(i+1)%a],B[j%b]];i+=1
  else:yield [A[i%a],B[(j+1)%b],B[j%b]];j+=1
def boundary(f):
 e=np.stack((f,np.roll(f,-1,1)),-1).reshape(-1,2)
 s,ct=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
 n=defaultdict(list)
 for a,b in s[ct==1]:n[a].append(b);n[b].append(a)
 path=[min(n)]
 for j in range(1,len(n)):
  a,b=n[path[-1]];path.append(a if a not in path else b)
 assert len(set(path))==len(n)
 return np.array(path)
def tri(Q):
 return np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
def orient(F,p):
 neigh=defaultdict(list)
 for i,q in enumerate(F):
  for a,b in zip(q,q[1:]+q[:1]):neigh[min(a,b),max(a,b)].append((i,a<b))
 graph=defaultdict(list)
 for v in neigh.values():
  if len(v)==1:continue
  assert len(v)==2
  (i,a),(j,b)=v
  graph[i].append((j,a==b));graph[j].append((i,a==b))
 flip={0:False};stack=[0]
 while stack:
  i=stack.pop()
  for j,x in graph[i]:
   if j in flip:assert flip[j]==(flip[i]^x)
   else:flip[j]=flip[i]^x;stack.append(j)
 assert len(flip)==len(F)
 F=[q[::-1]if flip[i] else q for i,q in enumerate(F)]
 Q=np.array([q for q in F if len(q)==4],np.int32).reshape(-1,4)
 T=np.array([q for q in F if len(q)==3],np.int32).reshape(-1,3)
 f=np.vstack((T,tri(Q)))
 a,b,c=p[f].transpose(1,0,2)
 if (a*np.cross(b,c)).sum()<0:T=T[:,::-1];Q=Q[:,::-1]
 return T.copy(),Q.copy()
def topology(p,T,Q):
 f=np.vstack((T,tri(Q)))
 edges=np.column_stack((f.ravel(),np.roll(f,1,axis=1).ravel()))
 W=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(p),len(p))).tocsr()
 W=W.maximum(W.T)
 assert W.max()==1 and W.min()==0
 return f,diags(1/np.asarray(W.sum(1)).ravel())@W
def normals(p,f):
 a,b,c=p[f].transpose(1,0,2);n=np.cross(b-a,c-a)
 v=np.zeros_like(p)
 for j in range(3):np.add.at(v,f[:,j],n)
 return unit(v)
def put(coords,region):
 i=len(P);P.extend(coords);regions.extend(np.broadcast_to(region,len(coords)))
 return np.arange(i,len(P))
def bridge(a,b):
 assert len(a)==len(b)
 F.extend(np.column_stack((a,np.roll(a,-1),np.roll(b,-1),b)).tolist())
def cap(loop,rc):
 # Radial pole only under the independent head or on the unsupported sole.
 v=put([np.mean([P[k]for k in loop],axis=0)],rc)[0]
 F.extend([[i,j,v]for i,j in zip(loop,np.roll(loop,-1))])
def curves(data):
 x=np.array(data);return PchipInterpolator(x[:,0],x[:,1:])
raw={k:weld(k) for k in [559,844,848,849,959,960]}
P=[];F=[];regions=[];source={};arms=[];hips=[];zones=defaultdict(list)
# The trunk has 64 longitudinal meridians, with two rectangular patches
# converted to 32-edge deltoid sockets. All joins share actual vertices.
N=64
trunk=curves([[890,146,1,80],[910,141,-1,81],[930,137,-4,83],[946,134,-5,84],[964,129,-7,83],
 [989,116,-12,76],[1015,102,-17,70],[1040,93,-23,65],[1070,84,-27,61],[1100,74,-31,56],
 [1120,70,-32,53],[1140,71,-29,54],[1160,75,-21,59],[1180,80,-15,65],
 [1200,84,-11,72],[1220,86,-9,79],[1240,89,-7,84],[1260,96,-6,86]])
zs=[895,906,918,930,942,954,966,978,990,1005,1020,1035,1050,1065,1080,1095,1110,1125,1140,1155,1170,1185,1200,1210,1220,1230,1240,1250,1260,1270]+list(range(1280,1361,10))+[1366,1372,1378,1385,1392,1401,1411,1421,1431,1441,1451,1461,1471,1480,1485]
rings={}
for z in zs:
 if z<1260:
  rx,cy,ry=trunk(z);a=ring(N,z,0,cy,rx,ry)
  x,y,_=a.T
  y-=np.exp(-((abs(x)-40)/35)**2-((z-1212)/55)**2)*ramp(-y,15,55)*4.4
  y+=np.exp(-((np.abs(x)-66)/52)**2-((z-909)/42)**2)*ramp(y,20,65)*3.8
 if z>=1230:
  b=profile(559,z,N)
  a=b if z>=1260 else a+(b-a)*ramp(z,1220,1260)
 R=rings[z]=put(a,3 if z<=966 else 2 if z<1240 else 1)
 if z!=zs[0]:
  for k in range(N):
   if 1280<z<=1360 and (12<=k<20 or 44<=k<52):continue
   F.append([prev[k],prev[(k+1)%N],R[(k+1)%N],R[k]])
 prev=R
cap(prev,1)
for side in [0,1]:
 sg=1-2*side
 # Shared sagittal saddle, eight edges from posterior to anterior between the thighs.
 first=rings[895]
 if not side:
  p0=np.array(P[first[0]]);p1=np.array(P[first[32]])
  mid=[]
  for t in np.arange(1,8)/8:
   q=p1+(p0-p1)*t
   q[2]-=49*np.sin(t*np.pi)**.74
   mid.extend(put([q],3))
  for j in range(1,8):
   # Fan the half-waist out from the saddle and ease the load into three levels.
   for z,fall in [(895,9.),(906,4.)]:
    for k in [j,32-j,32+j,64-j]:P[rings[z][k]][2]-=fall*np.exp(-(j/4.5)**2)
 A=np.r_[first[(sg*np.arange(33))%64],mid].astype(int)
 hips.append(A)
 # Match leg position on the original silhouette. Inner poles open into a real crotch.
 for iz,z in enumerate([866,848,834,820,806,792,778,762,744,726,708,690,672,654,636,618,601,586,574,564,554,544,534,522,508,493,478]):
  q=profile(849,z,40,sg);q[:,0]*=sg
  # Profile coordinates run around a different centre on the mirrored limb.
  if side:q=q[(-np.arange(40))%40]
  q=np.roll(q,6,axis=0)
  if iz<4:
   u=np.arange(40)
   t=circ(40)-6*2*np.pi/40
   q=ring(40,z,80,-1-iz*1.9,67+iz,73,t[0])*.73+q*.27
   g=np.exp(-((u-36+20)%40-20)**2/18.)
   q[:,2]-=[28,18,9,4][iz]*g
   q[:,0]-=[7,4,1,0][iz]*g
  q[:,0]*=sg
  if z<=493:
   v=profile(959+side,z-9,40)
   v=(v-v.mean(0))*.87+v.mean(0);v[:,2]=z
   if side:v=v[(-np.arange(40))%40]
   v=np.roll(v,6,axis=0)
   q+=(v-q)*(.60 if z==478 else .2)
  B=put(q,(10 if z>=564 else 12)+side);bridge(A,B);A=B
  zones['leg'+str(side)].append(A)
 # Ankle and instep follow the character's boot envelope. The sole is inside the shoe, not on the floor.
 for z in [464,448,432,416,400,380,360,340,320,300,280,260,240,220,200,180,165,151,139,127,115,104,94,85]:
  q=profile(959+side,z,40)
  q=(q-q.mean(0))*(.843 if z>150 else .81)+q.mean(0)
  if side:q=q[(-np.arange(40))%40]
  q=np.roll(q,6,axis=0)
  B=put(q,(12 if z>=139 else 14)+side);bridge(A,B);A=B
 for z,heel,toe,rx in [(77,62,-45,24),(69,64,-56,25),(61,65,-70,26),(54,65,-86,27),(48,65,-102,28),(43,64,-119,29),(38,62,-134,30),(33,59,-142,30),(28,53,-143,29),(24,43,-135,24)]:
  q=ring(40,z,84,(heel+toe)/2,rx,(heel-toe)/2,-6*2*np.pi/40)
  q[:,0]=sg*(84+(q[:,0]-84)*(1-.115*np.exp(-((q[:,1]+12)/34)**2))-.04*np.maximum(-q[:,1],0))
  q[:,2]+=ramp(q[:,1],-75,10)*ramp(z,61,25)*13
  B=put(q,14+side);bridge(A,B);A=B
 cap(A,14+side)
 # Shoulder socket: clockwise in anatomical Y/Z, beginning at the upper edge.
 c=16 if not side else 48
 aperture=[rings[1360][c+i*sg]for i in range(4)]+[rings[z][c+4*sg]for z in range(1360,1280,-10)]+[rings[1280][c+i*sg]for i in range(4,-4,-1)]+[rings[z][c-4*sg]for z in range(1280,1360,10)]+[rings[1360][c+i*sg]for i in range(-4,0)]
 A=np.array(aperture)
 assert len(set(A))==32
 t=circ(32)
 q=np.column_stack((116+20*np.cos(t),14+32*np.sin(t),1318+34*np.cos(t)))
 q[:,0]*=sg
 for i,x in zip(A,q):P[i]=x
 for i in A:zones['axilla'].append(i)
 r0=bind[37]*1000;U=unit(bind[41]-bind[37]);L=unit(np.cross(U,[0,1,0]));Y=np.cross(L,U)
 # Smooth arm centreline and silhouette, with denser cubital loops.
 ar=curves([[43,0,-5,32,32],[61,-1,-4,31,31],[98,-4,-2,29,29],[150,-7,2,27,28],
 [195,-8,5,26,27],[222,-8,5,25,25],[245,-8,6,24,25],[270,-7,6,25,26],[297,-6,6,26,27],[325,-6,6,25,26],[354,-5,5,23,24]])
 hand=848 if not side else 844
 p,f,j,w0,old=raw[hand];edge=boundary(f)
 v=p[edge].copy();v[:,0]*=sg
 def ph(a):return np.unwrap(np.arctan2((a-a.mean(0))@Y,(a-a.mean(0))@L))
 if ph(v)[-1]<ph(v)[0]:edge=edge[::-1];v=v[::-1]
 k=np.argmin(abs(wrap(ph(v))));edge=np.roll(edge,-k)
 for i in [43,55,70,86,102,118,134,150,166,182,198,212,224,234,244,254,264,274,286,298,310,322,334,345,356]:
  dx,dy,u,v=ar(min(i,354))
  q=r0+U*i+L*(dx+u*np.cos(t[:,None]))+Y*(dy+v*np.sin(t[:,None]))
  q[:,0]*=sg
  B=put(q,(4 if i<244 else 6)+side);bridge(A,B);A=B
  zones['arm'+str(side)].append(A)
 hi=put(p,8+side);F.extend(hi[f].tolist())
 source[hand]=(hi,j,w0,old)
 # Join the exact retained palm mesh to a common forearm loop without any coincident seam.
 F.extend(zipper(A,hi[edge]))
 zones['wrist']+=list(A)

# Remove unused vertices at the patch centres. Make consistent face windings.
p=np.asarray(P);reg=np.array(regions,'i')
T,Q=orient(F,p)
use=np.unique(np.r_[Q.ravel(),T.ravel()])
remap=np.full(len(p),-1,int);remap[use]=np.arange(len(use))
T=remap[T];Q=remap[Q];p=p[use];reg=reg[use]
for k in zones:zones[k]=remap[zones[k]]
f,W=topology(p,T,Q)
assert np.all(W.sum(1)>.99)
# Local quad fairing around the shared saddle, deltoid and wrist.
def average(p,t):
 return p+t[:,None]*(W@p-p)
def propagate(q,it):
 for _ in range(it):q=np.maximum(q,.79*(W@q))
 return q
mark=np.zeros(len(p));mark[zones['axilla']]=1
mark[remap[hips]]=1
mark=propagate(mark,7)
for _ in range(8):p=average(p,.48*mark)
for _ in range(3):
 p=average(p,.45*np.isin(reg,[4,5,6,7,14,15]))
x,y,z=p.T
Skin=np.zeros((len(p),156));oldidx=np.full(len(p),-1,'i')
# Spine/rib/chest weights distributed over overlapping ranges with smooth end derivatives.
g=ramp(z,952,1128);v=ramp(z,1120,1281)
Skin[:,1]=1-g;Skin[:,2]=g*(1-v);Skin[:,3]=g*v
# Preserve the measured neck weights, gradually remap the shoulder.
q=raw[559];d,i=cKDTree(q[0]).query(p,k=7)
b=np.zeros_like(Skin);wt=1./(.3+d**2);wt/=wt.sum(1,keepdims=True)
np.add.at(b,(np.arange(len(p))[:,None,None],q[2][i]),wt[:,:,None]*q[3][i])
Skin+=(b-Skin)*ramp(z,1220,1305)[:,None]
for side in [0,1]:
 sg=1-2*side;h=101+side*8;a=37+side*27
 ii=np.isin(reg,[4+side,6+side])
 t=(p-bind[a]*1000)@(U*[sg,1,1])
 shoulder=ramp(t,-7,81)
 twist=ramp(t,64,221)
 elbow=ramp(t,192,298)
 roll=ramp(t,257,415)
 h0=np.where(ii,1.,ramp(sg*x,60,139)*ramp(z,1232,1310)*ramp(z,1380,1344))
 b=np.zeros_like(Skin)
 b[:,3]=(1-shoulder)*.29
 b[:,a-1]=(1-shoulder)*.71
 b[:,a]=shoulder*(1-elbow)*(1-twist)
 b[:,a+1]=shoulder*(1-elbow)*twist
 b[:,a+2]=elbow*(1-roll)
 b[:,a+3]=elbow*roll
 Skin+=(b-Skin)*h0[:,None]
 # Shorter blend along the outer iliac ridge, broad along inner thigh.
 u=(2*side-1)
 hip=ramp(z,961.,813.)*np.where(reg==3,ramp(sg*x,-28,28),ramp(sg*x,-2,6))*np.isin(reg,[3,10,11])
 Skin[:,1]-=hip
 Skin[:,h]+=hip
 ii=np.isin(reg,[10+side,12+side,14+side])&(z<812)
 twist=ramp(z,813,584)
 knee=ramp(z,605,491)
 calf=ramp(z,389,174)
 foot=ramp(z,163,77)
 b[:]=0
 b[:,h]=(1-twist);b[:,h+1]=twist*(1-knee)
 b[:,h+2]=twist*knee*(1-calf);b[:,h+3]=calf*(1-foot)
 b[:,h+6]=foot
 Skin[ii]=b[ii]
 hi,j,w0,old=source[848 if not side else 844]
 hi=remap[hi];oldidx[hi]=old+sel(848 if not side else 844).start
 Skin[hi]=0;np.add.at(Skin,(hi[:,None],j),w0)
Skin=np.maximum(Skin,0)
for _ in range(4):
 factor=(.16+.44*mark)*(oldidx<0)
 Skin+=(W@Skin-Skin)*factor[:,None]
def encode(W):
 ix=np.argsort(-W,axis=1,kind='stable')[:,:4];v=np.take_along_axis(W,ix,1)
 v[v<1e-5]=0
 v/=v.sum(1,keepdims=True);ix[v==0]=0
 assert np.all(np.isfinite(v))
 return ix.astype('u1'),v.astype('f')
def export(name,p,T,Q,ww,reg,colour,**extras):
 ff,_=topology(p,T,Q)
 a,b,c=p[ff].transpose(1,0,2);area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
 ix,wt=encode(ww)
 print(name,'tri/quad',len(T),len(Q),'area min',area.min(), 'volume',np.sum(a*np.cross(b,c))/6e6)
 audit(p,ff)
 np.savez(D/(name+'.npz'),pos=(p*.001).astype('f'),faces=ff.astype('i'),tri=T.astype('i'),quad=Q.astype('i'),ids=ix,weights=wt,
     region=reg.astype('i'),color=np.tile(np.frombuffer(bytes.fromhex(colour),np.uint8)/255.,(len(p),1)).astype('f'),**extras)
def shorts():
 # Front, back, dual cuff and shared crotch. Tailor to the actual body panel:
 # shared anchor IDs transfer exact body deformation, new facing rings turn each hem inward.
 n=normals(p,f)
 mask=((reg==3)|(reg==10)|(reg==11))&(z>799)&(z<979)
 panels=Q[mask[Q].all(1)]
 points=np.unique(panels)
 idx=np.full(len(p),-1,'i');idx[points]=np.arange(len(points))
 faces=idx[panels].tolist()
 co=p[points];no=n[points]
 e=np.stack([panels,np.roll(panels,-1,1)],-1).reshape(-1,2)
 ed,ct=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
 edge=ed[ct==1];rim=np.unique(edge)
 group=comps(len(p),edge)
 print('shorts hems',len(rim),np.unique(group[rim],return_counts=True)[1])
 assert len(set(group[rim]))==3
 margin=3.4+1.1*ramp(co[:,2],939,966)+1.1*ramp(co[:,2],834,806)
 margin*=1.-.35*ramp(abs(co[:,0]),26,0)
 # Turned hems are connected to the original panel without an inner duplicate shell.
 rings0=idx.copy();pieces=[points];hems=[margin]
 for widen,shift in [(4.85,1.55),(3.8,2.25),(1.75,1.8)]:
  sub=np.full(len(p),-1,'i');sub[rim]=sum(map(len,pieces))+np.arange(len(rim))
  for i,j in edge:faces.append([rings0[i],rings0[j],sub[j],sub[i]])
  rings0=sub;pieces.append(rim);hems.append(np.full(len(rim),widen))
 ids=np.concatenate(pieces)
 offset=n[ids]*np.concatenate(hems)[:,None]
 offset[len(points):,2]+=np.repeat([1.55,2.25,1.8],len(rim))*np.where(z[ids[len(points):]]>900,1,-1)
 M=p[ids]+offset
 shT,shQ=orient(faces,M)
 export('shorts',M,shT,shQ,Skin[ids],reg[ids],'202854',anchor=ids.astype('i'),offset=(offset*.001).astype('f'))
if __name__=='__main__':
 export('body',p,T,Q,Skin,reg,'ffe2dc',old_index=oldidx)
 np.savez(D/'rings.npz',**zones)
 shorts()
