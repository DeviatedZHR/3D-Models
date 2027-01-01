"""Build a closed fabric underlayer from measured cross-sections and the character's rest skeleton.
Inputs and SDF in millimetres. The exported surface is in metres, Blender XYZ, +Z up.
"""
import numpy as np, sys, json
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix,diags
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'V45/Engine'))
from skin import rig,bind,sel,xyz,ids,w,tris
names=[b['name']for b in rig]
def cubic(knots):
 a=np.array(knots,float)
 fn=PchipInterpolator(a[:,0],a[:,1:],axis=0)
 def interp(t):return fn(t.clip(a[0,0],a[-1,0])).T
 return interp
def smooth(x):
 a=np.clip(x,0.,1.);return a*a*(3.-2.*a)
def smin(a,b,k):
 return np.minimum(a,b)-np.maximum(0.,k-abs(a-b))**2/(4*k)
def smax(a,b,k):return -smin(-a,-b,k)
# z, lateral half-width, centre, sagittal half-depth.
# Each ring lies under the measured 0946 dress or the cropped 0559 shell.
core=cubic([
 [807,76,-7,38],[834,102,-4,50],[858,116,0,58],[890,125,1,66],[926,126,-1,73],
 [946,123,-5,76],[971,116,-9,75],[990,108,-13,71],[1010,100,-18,67],
 [1030,92,-23,63],[1050,84,-26,60],[1070,77,-29,57],[1090,71,-31,54],
 [1115,65,-32,51],[1130,65,-31,49],[1140,67,-27,51],[1158,72,-18,57],
 [1185,79,-12,61],[1210,85,-7,66],[1240,85,-5,69],[1260,83,-3,64],
 [1280,85,0,57],[1300,88,6,48],[1320,84,9,36],[1332,70,12,26],[1340,44,15,15]])
# distance along shoulder-to-wrist axis, perpendicular offsets, half-radii.
arm=cubic([[-37,-3,0,18,19],[-17,-5,0,21,23],[0,-4,1,24,26],[35,-4,1,28,30],
 [70,-6,3,28,29],[115,-10,8,26,26],[170,-10,9,26,26],[208,-9,9,25,26],
 [247,-9,9,23,24],[275,-10,9,25,26],[310,-9,8,25,26],[352,-6,6,22,24],
 [371,-5,5,20,22],[386,-5,5,17,19],[406,-5,5,14,16]])
leg=cubic([[775,75,-13,58,58],[808,75,-11,63,64],[833,76,-8,63,62],[856,73,-3,62,62],
 [875,71,1,61,61],[905,66,3,57,55],[936,58,-3,44,43]])
A=bind[37]*1000
U=(bind[41]-bind[37]);U/=np.linalg.norm(U)
L=np.cross(U,[0.,1.,0.]);L/=np.linalg.norm(L)
Y=np.cross(L,U)
def field(p,details=False):
 x,y,z=p.T
 X=abs(x)
 rx,cy,ry=core(z)
 body=np.hypot(x*ry/rx,y-cy)-ry
 body=smax(smax(body,z-1342.,16.),819.-z,25.)
 cx,cy,rx,ry=leg(z)
 lower=np.hypot((X-cx)*ry/rx,y-cy)-ry
 lower=smax(smax(lower,z-928.,22.),772.-z,22.)
 v=np.column_stack((X,y,z))-A
 t=v@U;lat=v@L;dep=v@Y
 dx,dy,r1,r2=arm(t)
 side=np.hypot((lat-dx)*r2/r1,dep-dy)-r2
 side=smax(smax(side,t-402.,14.),-35.-t,15.)
 if details:return body,side,lower,t
 return smin(smin(body,lower,30.),side,20.)
def nets(h):
 # Dual surface net. A vertex is the mean of the true edge crossings in its grid cell.
 # Grid offsets keep the mirror plane at the centre of a cell.
 axes=[h*np.arange(-45.5,46),h*np.arange(-16.13,16),h*np.arange(68.21,146)]
 shape=tuple(len(a)for a in axes)
 p0=np.array([a[0]for a in axes])
 pts=np.stack(np.meshgrid(*axes,indexing='ij'),axis=-1)
 vals=field(pts.reshape(-1,3)).reshape(shape)
 neg=vals<0
 for axis in range(3):assert not neg.take([0,-1],axis).any()
 N=np.prod(shape);avg=np.zeros((N,3));degree=np.zeros(N,int)
 strides=np.array([shape[1]*shape[2],shape[2],1]);corn=np.eye(3,dtype=int)
 tiles=[]
 for a in range(3):
  u,v=corn[(a+1)%3],corn[(a+2)%3]
  start=np.column_stack(np.where(np.diff(neg,axis=a)))
  i=start@strides;j=i+strides[a]
  q=vals.ravel()[i];frac=q/(q-vals.ravel()[j])
  point=start.astype(float);point[:,a]+=frac
  off=np.array([-u-v,-v,0*u,-u])@strides
  quads=i[:,None]+off
  quads[q>0]=quads[q>0,::-1]
  for m in quads.T:
   np.add.at(avg,m,point);np.add.at(degree,m,1)
  tiles.append(quads)
 active=degree>0
 a=avg[active]/degree[active,None]*h+p0
 f=(active.cumsum()-1)[np.vstack(tiles)]
 d1=np.linalg.norm(a[f[:,0]]-a[f[:,2]],axis=1)
 d2=np.linalg.norm(a[f[:,1]]-a[f[:,3]],axis=1)
 f[d1>d2]=np.roll(f[d1>d2],1,axis=1)
 tri=np.vstack((f[:,[0,1,2]],f[:,[0,2,3]])).astype(np.int32)
 edge=np.vstack((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]))
 adj=coo_matrix((np.ones(len(edge)),edge.T),shape=(len(a),len(a))).tocsr()
 assert (adj-adj.T).nnz==0 and adj.max()==1
 assert len(a)-len(edge)//2+len(tri)==2
 adj=diags(1/np.asarray(adj.sum(1)).ravel())@adj
 for step in range(7):
  a+=.55*(adj@a-a)
  g=np.stack([(field(a+e)-field(a-e))/.2 for e in .1*corn],axis=-1)
  a-=.8*field(a)[:,None]*g/np.maximum(.25,(g*g).sum(1,keepdims=True))
 a+=.22*(adj@a-a)
 return a,tri,adj
def influence(p,adj):
 n=len(p);x,y,z=p.T
 body,side,lower,t=field(p,True)
 W=np.zeros((n,len(rig)))
 lateral=smooth((body-side+30.)/65.)
 # At the shoulder share rotation across clavicle, ribcage and first upper-arm segment.
 chest=smooth((z-1105)/123);rib=smooth((z-979)/154)
 W[:,1]=(1-lateral)*(1-rib)
 W[:,2]=(1-lateral)*rib*(1-chest)
 W[:,3]=(1-lateral)*rib*chest
 for suffix,mask in [('.L',x>=0),('.R',x<0)]:
  shoulder=smooth((t+21.)/85.)
  blend=smooth((t-75.)/135.)
  # A small, continuous share of forearm rotation through the upper sleeve.
  # The source sleeve carries a forearm-parented support chain even above the elbow.
  elbow=.166*smooth((t-24.)/88.)+.834*smooth((t-177.)/147.)
  twist=smooth((t-265.)/112.)
  for name,ratio in [('Shoulder',1-shoulder),('UpperArm_1',shoulder*(1-blend)),('UpperArm_2',blend*(1-elbow)),('Forearm_1',elbow*(1-twist)),('Forearm_2',twist)]:
   W[:,names.index('DEF-'+name+suffix)]+=lateral*mask*ratio
 # Inherit the actual 0850 pelvic blend while transitioning to the torso above its waist seam.
 low=z<991
 s=sel(850)
 idx=np.unique((xyz[s]*1.e6).round(0),axis=0,return_index=True)[1]
 d,kn=cKDTree(xyz[s][idx]*1000).query(p[low],k=12)
 kn=idx[kn];wt=np.exp(-(d-d[:,:1])/9.);wt/=wt.sum(1,keepdims=True)
 pattern=np.zeros((low.sum(),len(rig)))
 np.add.at(pattern,(np.arange(low.sum())[:,None,None],ids[s][kn]),wt[:,:,None]*w[s][kn])
 thigh=smooth((805-z[low])/40.)
 # Blend longitudinally through hip flexion. Preserve measured side-specific cuff weights.
 thigh=thigh.clip(0,1)
 pattern*=1-thigh[:,None]
 pattern[np.arange(low.sum()),np.where(x[low]>=0,101,109)]+=thigh
 t0=smooth((985.-z[low])/51.)
 hinge=1-smooth((z[low]-804)/150)
 left=smooth((x[low]+53.)/106.)
 blend=np.zeros_like(pattern)
 blend[:,1]=1.-hinge
 blend[:,101]=hinge*left
 blend[:,109]=hinge*(1-left)
 pattern=.3*pattern+.7*blend
 W[low]+=t0[:,None]*(pattern-W[low])
 for _ in range(4):W=.48*W+.52*(adj@W)
 k=np.argsort(-W,axis=1)[:,:4]
 v=np.take_along_axis(W,k,axis=1)
 v[v<.0003]=0;k[v==0]=0
 v/=v.sum(1,keepdims=True)
 region=np.where(z<974,4,1)
 region=np.where((z<857)&(lower<body),np.where(x>=0,5,6),region)
 region=np.where(lateral>.45,np.where(x>=0,2,3),region)
 return k.astype('u1'),v.astype('f'),region.astype('i')
if __name__=='__main__':
 p,f,adj=nets(9.7)
 k,v,r=influence(p,adj)
 # Taper the layer beneath the armhole facing and cuff, preserving the hand overlap.
 body,side,lower,t=field(p,True)
 dx,dy,r1,r2=arm(t)
 centre=A+t[:,None]*U+dx[:,None]*L+dy[:,None]*Y
 centre[:,0]*=np.sign(p[:,0])
 mask=smooth((t-45)/60)*(1.-smooth((t-270)/79))*smooth((body-side)/50)
 p-=.088*mask[:,None]*(p-centre)
 normal=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
 volume=(normal*p[f[:,0]]).sum()/6e6
 print(p.shape,f.shape,volume,np.bincount(r),np.max(abs(v.sum(1)-1)))
 assert volume>0
 np.savez(P/'candidate.npz',pos=(p*.001).astype('f'),faces=f,ids=k,weights=v,region=r)
