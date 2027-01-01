"""V53.2 | Straighten the two inner sleeve generators without moving the cuff or shoulder cap."""
from pathlib import Path
import json
import numpy as np
from sleeve12 import spin,mesh,points,frame
from sleeve13 import coords
length=lambda a:np.linalg.norm(a,axis=-1)
def sm(a):
 u=np.clip(a,0.,1.);return u*u*(3.-2.*u)
def edge(o):
 e=np.empty((len(o.data.edges),2),dtype='i')
 o.data.edges.foreach_get('vertices',e.ravel())
 return e
def write(o,name,d):
 sk=o.data.shape_keys;k=sk.key_blocks[name]
 q=coords(k.data);q+=d
 k.data.foreach_set('co',np.ascontiguousarray(q*.001,'f').ravel())
 sk.update_tag();o.data.update();o.update_tag()
def fair(p,side):
 x,y,z=p.T;u=np.abs(x)
 # Moving the whole recess together preserves the cross-sectional radius and the elbow fold.
 base=[1020,1030,1040,1050,1060,1070,1080,1090,1100,1110,1120,1130,1140,1150,1160,1170,1180,1190,1200,1210,1220,1230,1240,1250]
 old=([203.3,195.,185.3,179.8,175.8,171.7,165.9,160.2,155.2,150.6,145.9,141.6,139.1,136.6,135.3,132.4,132.,128.5,128.3,128.4,128.7,126.2,122.6,121.8] if side=='R' else
      [199.4,189.8,180.9,171.8,167.5,163.2,158.6,154.,149.5,146.4,142.9,139.3,135.5,131.6,128.5,127.,126.8,123.8,122.7,123.1,125.1,124.5,122.7,122.7])
 margin=np.interp(z,base,old)
 goal=np.interp(z,[1020,1100,1150,1170,1180,1190,1200,1210,1220,1230,1240,1250],
                [197.,164.,144.,135.,129.,123.,119.,118.,119.,121.,122.,123.])
 w=sm((1253.-z)/27.)*sm((z-1024.)/42.)*sm((margin+74.-u)/65.)
 dx=(goal-margin)*w
 return np.c_[np.sign(x)*dx,0.*x,0.*x]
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
  lower=np.maximum(.83*static,np.minimum(posed/1.909,static))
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
