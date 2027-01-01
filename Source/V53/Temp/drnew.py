"""Additional shoulder ease. Calibration uses two elevations to edit the existing drivers."""
import numpy as np
from sleeve12 import spin,mesh,points,lengths,frame
from sleeve13 import smooth
def fit(rest,pose,edge,pin):
 _,first,inv=np.unique(np.round(np.hstack([rest,pose]),2),axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
 p=rest[first];q=pose[first];x,y,z=p.T;x=abs(x)
 reach=smooth((x-40)/30)*smooth((67-y)/52)*smooth((z-1055)/45)*smooth((1350-z)/42)
 reach*=smooth(((-y)-16)/31)*smooth((1306-z)/26)
 reach[inv[pin]]=0
 cap=reach*22
 e,f=np.unique(np.sort(inv[edge],axis=1),axis=0).T
 l=lengths(p[e]-p[f]);use=(l>1.)&(reach[e]+reach[f]>.01)
 e=e[use];f=f[use];l=l[use]
 def total(a):return np.stack([np.bincount(e,v,minlength=len(q))-np.bincount(f,v,minlength=len(q))for v in a.T],1)
 weights=np.clip(l/13.,.5,2.5)
 weight=smooth((-(y[e]+y[f])*.5+18)/60)*smooth(((z[e]+z[f])*.5-1065)/65)
 bound=l*(1.32-.18*weight)
 spring=.020*weights
 deg=np.bincount(np.r_[e,f],weights=np.tile(weights+spring,2),minlength=len(q))
 alpha=.84/np.maximum(2.,deg)
 v0=q[e]-q[f];d=np.zeros_like(q)
 for t in range(260):
  dd=d[e]-d[f];v=v0+dd;w=lengths(v)
  amt=(np.maximum(w-bound,0)+.25*np.minimum(w-.84*l,0))/np.maximum(.0001,w)
  g=np.maximum(np.clip((1.67-w/l)/.45,.015,1.),np.clip((w/l-1.8)/.35,.0,1.))
  grad=total(v*(amt*weights*g)[:,None]+dd*spring[:,None])
  if t>=210:grad=total(v*(np.maximum(0.,w-l*1.83)/np.maximum(.01,w))[:,None]*weights[:,None])
  d-=alpha[:,None]*grad+.001*d
  d*=np.minimum(1.,cap/np.maximum(.00001,lengths(d)))[:,None]
 return d[inv]
def apply(sc,ob):
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 o=ob['0940'];m=o.data
 pin=np.array([g.value>0 for g in m.attributes['pin50_2'].data])
 edge=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',edge.ravel())
 frame(sc,1);rest=points(mesh(o))
 pending=[];report={}
 for f,title in [(37,'外展上举'),(13,'肩高展臂')]:
  frame(sc,f);pose=points(mesh(o));mod=mesh(o);mod.calc_loop_triangles()
  tris=np.empty((len(mod.loop_triangles),3),'i');mod.loop_triangles.foreach_get('vertices',tris.ravel())
  pairs=np.concatenate([edge,tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]],0)
  dx=fit(rest,pose,pairs,pin)
  # Use the remaining measured edge slack at folded returns.
  e,f=edge.T
  l=lengths(rest[f]-rest[e])
  v0=pose[f]-pose[e]
  bound=np.maximum(1.835*l,lengths(v0))
  for turn in range(12):
   v=v0+dx[f]-dx[e]
   high=(lengths(v)>bound+.0001)&(l>1.96)
   j=np.unique(np.r_[e[high],f[high]])
   dx[j]*=.76
  # Invert the 12-point affine maintenance in the source side panel.
  def attr(n,ty):
   tmp=np.empty(len(dx),ty);m.attributes[n].data.foreach_get('value',tmp)
   return tmp
  I=np.stack([attr('v5213_src'+str(j),'i') for j in range(12)],1)
  W=np.stack([attr('v5213_w'+str(j),'f') for j in range(12)],1).astype(float)
  B=1-W.sum(1);idx=np.unique(I)
  T=(I[:,:,None]==idx[None,None,:]).astype(float)
  K=np.einsum('ijk,ij->ik',T,W)
  anchors=np.linalg.solve(np.diag(B[idx])+K[idx],dx[idx])
  dx=(dx-K@anchors)/B[:,None]
  M=spin(arm,o)
  iv=np.linalg.inv(M.transpose((0,2,1))@M+np.eye(3)*.0003)@M.transpose((0,2,1))
  d=np.einsum('ijk,ik->ij',iv,dx)
  d*=np.minimum(1.,72./np.maximum(.0001,lengths(d)))[:,None]
  for side,sg in [('L',1),('R',-1)]:
   k=m.shape_keys.key_blocks['V5212 · '+title+' '+side]
   pending.append((k,d*(rest[:,0]*sg>0)[:,None]))
  report[title]=round(float(lengths(d).max()),3)
 frame(sc,0)
 for key,d in pending:
  p=np.empty(d.shape,'f');key.data.foreach_get('co',p.ravel())
  p+=d*.001
  key.data.foreach_set('co',p.ravel())
 m.shape_keys.update_tag();m.update();frame(sc,0)
 return report
