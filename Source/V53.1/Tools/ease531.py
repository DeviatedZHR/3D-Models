import numpy as np
from sleeve12 import spin,mesh,points,lengths,frame
from sleeve13 import smooth
def fit(rest,pose,edge,pin,raw):
 _,first,inv=np.unique(np.round(np.hstack([rest,pose]),2),axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
 p=rest[first];q=pose[first];x,y,z=p.T;x=abs(x)
 reach=smooth((x-49+19*smooth((z-1256)/20))/30)*smooth((z-1035)/75)*smooth((1340-z)/38)
 reach*=(smooth((-5.523484-y)/26)*smooth((1309-z)/21)+.38*smooth((y-13)/34)*smooth((1310-z)/52)*smooth((z-1110)/50))
 reach[inv[pin]]=0
 cap=reach*25.648061
 e,f=np.unique(np.sort(inv[edge],axis=1),axis=0).T
 l=lengths(p[e]-p[f]);use=(l>1.)&(reach[e]+reach[f]>.0001)
 e=e[use];f=f[use];l=l[use]
 def total(a):return np.stack([np.bincount(e,v,minlength=len(q))-np.bincount(f,v,minlength=len(q))for v in a.T],1)
 weights=np.clip(l/12.,.4,3.)
 weight=smooth((-(y[e]+y[f])*.5+16)/66)*smooth(((z[e]+z[f])*.5-1060)/72)
 bound=l*(1.218483-0.060922*weight)
 spring=0.01213*weights
 deg=np.bincount(np.r_[e,f],weights=np.tile(weights+spring,2),minlength=len(q))
 alpha=.93/np.maximum(2.,deg)
 v0=q[e]-q[f];base=lengths(v0);d=np.zeros_like(q)
 for t in range(245):
  dd=d[e]-d[f];v=v0+dd;w=lengths(v)
  amt=(np.maximum(w-bound,0)+.35*np.minimum(w-.84*l,0))/np.maximum(.0001,w)
  g=np.clip((1.48483-w/l)/.18,.01,1.)
  g*=np.clip((1.434825-base/l)/.16,.08,1.)
  hi=np.maximum(0.,w-1.74*l)/np.maximum(.001,w)
  grad=total(v*((amt*g+hi)*weights)[:,None]+dd*spring[:,None])
  d-=alpha[:,None]*grad+.0006*d
  d*=np.minimum(1.,cap/np.maximum(.00001,lengths(d)))[:,None]
 e,f=np.unique(np.sort(inv[raw],axis=1),axis=0).T
 use=(reach[e]+reach[f]>.0001)
 e=e[use];f=f[use]
 v0=q[e]-q[f];l=lengths(p[e]-p[f]);w=lengths(v0)
 target=np.minimum(np.maximum(l*1.462,w-.037*l),1.80*l)
 target=np.where(l<2,np.maximum(w,l*1.6),target)
 for t in range(64):
  v=v0+d[e]-d[f];w=lengths(v)
  frac=np.maximum(w-target,0.)/np.maximum(.001,w)
  mag=np.maximum(frac,0)
  a=mag/np.maximum(1.,np.bincount(np.r_[e,f],weights=np.tile(mag>1e-6,2),minlength=len(q))[e]+np.bincount(np.r_[e,f],weights=np.tile(mag>1e-6,2),minlength=len(q))[f])
  d-=total(v*a[:,None])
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
  dx=fit(rest,pose,pairs,pin,edge)
  # Split points coincide at rest and separate on the overhead gusset.
  # Preserve the original relative travel while the pose drivers fade out.
  assert np.linalg.norm(rest[104]-rest[106])<.001
  dx[[104,106]]=dx[106]*.83+dx[104]*.17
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
