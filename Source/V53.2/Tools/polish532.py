"""V53.2 | Blend lateral shoulder relief into the forearm while preserving cuff and seam fit."""
from sleeve532 import sm,write,edge,length,frame,spin,mesh,points,coords
import numpy as np

def fair(p,side):
 x,y,z=p.T;u=np.abs(x)
 line=197.6+.471*(1250-z)
 # Taper the outside ridge back into the bell. Keep its elbow fold and the medial generator.
 w=sm((1268.-z)/22.)*sm((z-1058.)/25.)*sm((u-line+15.)/13.)
 d=line-u
 dx=.39*np.clip(d,-4.,2.4)*sm((z-1091.)/24.)
 dx+=.135*np.minimum(0.,d)*sm((1115.-z)/24.)
 return np.c_[np.sign(x)*dx*w,0.*x,0.*x]
def apply(sc,ob):
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 rec={}
 for n,side in [('0938','L'),('0939','R')]:
  o=ob[n];m=o.data;e=edge(o)
  rest=coords(m.vertices)
  _,idx,rev=np.unique(np.round(rest,3),axis=0,return_index=True,return_inverse=True);rev=rev.ravel()
  links=np.unique(np.sort(rev[e],axis=1),axis=0)
  pin=np.asarray([a.value for a in m.attributes['pin50_2'].data],bool)
  dist=np.min(length(rest[:,None,:]-rest[None,pin,:]),axis=1)
  wt=sm((dist-4.)/17.)
  frame(sc,1);orig=points(mesh(o))
  def project(f,d):
   frame(sc,f);R=spin(rig,o)
   return np.einsum('nij,nj->ni',np.linalg.inv(R),d)
  frame(sc,171);rel=points(mesh(o))
  tweak=fair(rel,side)*wt[:,None]
  tweak=project(171,tweak)[idx][rev]
  relax='V523_RelaxFit'
  write(o,relax,tweak)
  frame(sc,1);base=points(mesh(o))
  # Preserve relaxed edge lengths where compression would starve animated regions of slack.
  def sample(f):
   frame(sc,f);return points(mesh(o))[idx]
  samples=np.asarray([sample(f) for f in (6,13,25,37,85,110,113,116,119,120,121,124,127,130,134,137,140,150,159,160,164,169)])
  a,b=links.T
  static=length(orig[idx][a]-orig[idx][b])
  posed=length(samples[:,a]-samples[:,b]).max(axis=0)
  lower=np.maximum(.91*static,np.minimum(posed/1.909,static))
  upper=1.35*static
  adjust=base[idx].copy()
  live=sm(length(tweak[idx])/.3)*wt[idx]
  for i in range(65):
   dif=adjust[a]-adjust[b];d=np.maximum(length(dif),.0001)
   delta=dif*(((d-lower).clip(max=0)+(d-upper).clip(0))/d)[:,None]
   step=np.column_stack([np.bincount(b,weights=delta[:,j],minlength=len(idx))-np.bincount(a,weights=delta[:,j],minlength=len(idx)) for j in range(3)])
   adjust+=live[:,None]*(.176*step+.0022*(base[idx]-adjust))
  delta=project(1,(adjust-base[idx])[rev])
  write(o,relax,delta)
  frame(sc,171);new=points(mesh(o))
  rec[n]=dict(peak_mm=round(float(length(new-rel).max()),4),moved=int((length(new-rel)>.001).sum()),pin_mm=float(length(new-rel)[pin].max()))
 frame(sc,0)
 return rec


