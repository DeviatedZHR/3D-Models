import numpy as np
from sleeve12 import spin,mesh,points,lengths,frame
from sleeve13 import smooth
def fit(rest,pose,tri,pin,raw):
 # Identify split points, preserving seam pins and the folded underarm gusset.
 _,first,inv=np.unique(np.round(np.hstack([rest,pose]),2),axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
 p=rest[first];q=pose[first];x,y,z=p.T;x=abs(x)
 reach=smooth((x-45+12*smooth((z-1258)/20))/28)*smooth((z-1060)/58)*smooth((1314-z)/24)*smooth((15-y)/36)
 reach*=1.-smooth((y+38)/28)*smooth((1177-z)/38)
 reach*=1.-smooth((y+33)/17)*smooth((z-1178)/30)*smooth((1279-z)/30)
 reach[inv[pin]]=0
 cap=reach*10.
 triangles=inv[tri];triangles=triangles[np.max(cap[triangles],1)>1.e-5]
 raw=inv[raw];raw=raw[np.max(cap[raw],1)>1.e-5]
 edges=np.vstack([raw,np.c_[triangles.ravel(),np.roll(triangles,-1,1).ravel()]])
 pairs,j=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True)
 j=j.ravel();te=j[len(raw):].reshape(-1,3);e,f=pairs.T
 native=np.zeros(len(e),bool);native[j[:len(raw)]]=True
 lens=lengths(p[e]-p[f]);l=np.maximum(1.,lens)
 vp=q[e]-q[f];base=lengths(vp)
 a,b,c=p[triangles].transpose(1,0,2)
 area=lengths(np.cross(b-a,c-a))*.5
 mass=np.maximum(1.,np.clip(area,2,360)/12)
 weight=np.minimum(2.,np.maximum(l/13.,.3))
 native_weight=native*weight
 bound=np.minimum(np.maximum(1.47*l,base-.02*l),1.845*l)
 bound=np.where(lens<2,np.maximum(base*1.02,1.8*l),bound)
 soft=np.minimum(bound,np.maximum(1.44*l,base-.05*l))
 def total(a):
  return np.stack([np.bincount(e,v,minlength=len(q))-np.bincount(f,v,minlength=len(q))for v in a.T],1)
 def normstep(w):
  return .89/np.maximum(.06,np.bincount(np.r_[e,f],weights=np.tile(w,2),minlength=len(q)))
 d=np.zeros_like(q)
 # Repeatedly solve the local elastic network, progressively reducing the allowable extension.
 for tau in [.29,.21,.155,.115,.09,.07,.05]:
  v=vp+d[e]-d[f];r=lengths(v)/l
  kink=np.maximum(np.where(lens[te]>2.,r[te],1.).max(1)-1.20,0)
  affinity=(1.+(kink/tau)**3)**-1
  effort=np.bincount(te.ravel(),weights=np.repeat(mass*affinity,3),minlength=len(e))
  effort*=np.minimum(.5,23./(l*l))*(lens>2.)
  stiff=native_weight*.010
  smoothness=.005*weight
  step=normstep(effort+stiff+smoothness)
  for h in range(120):
   dv=d[e]-d[f];v=vp+dv;w=lengths(v)
   dt=(np.maximum(w-1.213*l,0)+.16*np.minimum(w-.79*l,0))*effort
   dt+=np.maximum(w-soft,0)*stiff
   grad=total(v*(dt/np.maximum(.0001,w))[:,None]+dv*smoothness[:,None])
   d-=step[:,None]*grad+.0006*d
   d*=np.minimum(1.,cap/np.maximum(.00001,lengths(d)))[:,None]
   if h%4==3:
    for _ in range(3):
     v=vp+d[e]-d[f];w=lengths(v)
     over=(w>bound+.0001)&native
     if not over.any():break
     d-=normstep(over.astype(float))[:,None]*total(v*(np.where(over,w-bound,0)/np.maximum(.001,w))[:,None])
     d*=np.minimum(1.,cap/np.maximum(.00001,lengths(d)))[:,None]
 for it in range(100):
  v=vp+d[e]-d[f];w=lengths(v)
  over=(w>bound+.0001)&native
  if not over.any():break
  d-=normstep(over.astype(float))[:,None]*total(v*(np.where(over,w-bound,0.)/np.maximum(.001,w))[:,None])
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
  dx=fit(rest,pose,tris,pin,edge)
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
  p+=d*(.00038 if '外展上举' in key.name else .00007)
  key.data.foreach_set('co',p.ravel())
 m.shape_keys.update_tag();m.update();frame(sc,0)
 return report
