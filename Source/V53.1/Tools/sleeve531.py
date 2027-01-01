"""V53.1 | A tapered cylinder on the relaxed torso, signed edge constraints on driven poses.
Only existing sleeve keys are touched. Input and authored corrections use mm.
"""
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
def unfold(e,base,p,w,mode):
 # Equalize compressed bias directions independently from the upper-arm radial shaping.
 a,b=e.T;old=length(base[a]-base[b]);q=p.copy()
 lower=np.minimum(old,old*.8);upper=old*1.81
 for it in range(36):
  dif=q[a]-q[b];d=np.maximum(length(dif),.0001)
  err=(d-upper).clip(0) if mode=='dynamic' else (d-lower).clip(max=0)
  err=np.where(old>2,err,0)
  delta=dif*(err/d)[:,None]
  step=np.column_stack([np.bincount(b,weights=delta[:,i],minlength=len(q))-np.bincount(a,weights=delta[:,i],minlength=len(q))for i in range(3)])
  q+=w[:,None]*(.21*step+.012*(p-q))
 return q-p
def fair(p,e):
 # Monotone easing through the elbow of the belled sleeve. No material displacement along the seam.
 x,y,z=p.T;u=abs(x);s=np.sign(x)
 a=1250-z
 breadth=36.9+.102*a;centre=160.9+.365*a
 rx=u-centre;ry=y-(15.-.125*(a-70).clip(0,105))
 ry*=1.065
 radius=np.hypot(rx,ry)
 w=sm((a+20)/40)*sm((171-a)/51)
 w*=sm((u-138)/36)
 adj=np.clip((breadth-radius)*.44,-5.,5.)
 # soften the high elbow knuckles, preserve the elbow turn and cuff
 dx=adj*rx/np.maximum(radius,1)
 dy=adj*ry/np.maximum(radius,1)
 # move the outermost ridge towards the pattern edge
 dx+=(np.clip((centre+breadth)-u,-7,5)-dx)*.74*sm((rx-breadth+13)/10.)
 return np.column_stack([s*dx,dy,np.zeros_like(x)])*w[:,None]
def apply(sc,ob):
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 data={}
 for n,side in [('0938','L'),('0939','R')]:
  o=ob[n];m=o.data;e=edge(o)
  rest=coords(m.vertices);x,y,z=rest.T
  _,idx,rev=np.unique(np.round(rest,3),axis=0,return_index=True,return_inverse=True);rev=rev.ravel()
  links=np.unique(np.sort(rev[e],axis=1),axis=0)
  t=(abs(x)-247)*.679-(z-1189)*.735
  r=(abs(x)-247)*.735+(z-1189)*.679
  weight=sm((t+122)/35)*sm((109-t)/48)*sm((r+56)/29)
  weight*=sm((abs(x)-150.)/22.)
  weight=np.maximum(weight,.88*sm((t-14)/19)*sm((73-t)/20)*sm((r+77)/22))
  frame(sc,1);orig=points(mesh(o))
  def project(f,d):
   frame(sc,f);R=spin(rig,o)
   return np.einsum('nij,nj->ni',np.linalg.inv(R),d)
  frame(sc,171);rel=points(mesh(o))
  tweak=fair(rel,e)*sm((t+121)/23)[:,None]*sm((115-t)/38)[:,None]
  tweak=project(171,tweak)[idx][rev]
  relax='V523_RelaxFit'
  write(o,relax,tweak)
  if n=='0938':write(o,'529 · 左臂保留垂放',tweak)
  frame(sc,1);base=points(mesh(o))
  # Restore a uniform progression along over-compressed rear bias edges.
  wr=weight*sm((t+119)/21)
  def capture(f):
   frame(sc,f);return points(mesh(o))[idx]
  samples=np.asarray([capture(f)for f in (6,13,25,37,85,110,113,116,119,120,121,124,127,130,134,137,140,150,159,160,164,169)])
  frame(sc,137 if n=='0938' else 160);p=points(mesh(o))
  pose=p[idx];a,b=links.T;l0=length(base[idx][a]-base[idx][b]);ld=np.max(length(samples[:,a]-samples[:,b]),axis=0)
  # Severe compression in relaxed shoulder poses must borrow slack from neighbouring edges.
  adjust=base[idx].copy()
  initial=length(orig[idx][a]-orig[idx][b]);lower=np.maximum(.93*initial,np.minimum(ld/1.865,initial*1.32))
  lower=np.where(initial>1.8,lower,initial*.92)
  for i in range(38):
   dif=adjust[a]-adjust[b];d=np.maximum(length(dif),.0001)
   delta=dif*((d-lower).clip(max=0)/d)[:,None]
   step=np.column_stack([np.bincount(b,weights=delta[:,j],minlength=len(idx))-np.bincount(a,weights=delta[:,j],minlength=len(idx))for j in range(3)])
   adjust+=wr[idx,None]*(.14*step+.014*(base[idx]-adjust))
  delta=project(1,(adjust-base[idx])[rev])
  write(o,relax,delta)
  frame(sc,1);base=points(mesh(o))
  info={}
  for f,name in [(137 if n=='0938' else 160,'V5213 · 袖内缘松量 '+side),(121 if n=='0938' else 120,'V5212 · 肘窝松量 '+side)]:
   frame(sc,f);p=points(mesh(o));value=o.data.shape_keys.key_blocks[name].value
   if value<.1:continue
   move=unfold(links,base[idx],p[idx],weight[idx],'dynamic')[rev]
   d=project(f,move)/value
   d*=np.minimum(1.,3.3/np.maximum(length(d),.001))[:,None]
   write(o,name,d)
   info[name]=round(float(length(d).max()),4)
  # Finish the same coupled solve using the evaluated driven geometry: the bias keys overlap.
  upper=weight*sm((t+116)/20)
  for iteration in range(2):
   frame(sc,1);base=points(mesh(o))
   samples=np.asarray([capture(f)for f in (6,13,25,37,85,110,113,116,119,120,121,124,127,130,134,137,140,150,159,160,164,169)])
   ld=np.max(length(samples[:,a]-samples[:,b]),axis=0)
   lower=np.minimum(ld/1.915,initial*1.57)
   lower=np.where(initial>1.9,lower,initial*.86)
   adjust=base[idx].copy()
   for i in range(26):
    dif=adjust[a]-adjust[b];d=np.maximum(length(dif),.0001)
    delta=dif*((d-lower).clip(max=0)/d)[:,None]
    step=np.column_stack([np.bincount(b,weights=delta[:,j],minlength=len(idx))-np.bincount(a,weights=delta[:,j],minlength=len(idx))for j in range(3)])
    adjust+=upper[idx,None]*(.16*step+.01*(base[idx]-adjust))
   delta=project(1,(adjust-base[idx])[rev])
   write(o,relax,delta)
  frame(sc,171);new=points(mesh(o))
  data[n]=dict(peak_mm=round(float(length(new-rel).max()),4),moved=int((length(new-rel)>.001).sum()),keys=info)
 frame(sc,0)
 return data

