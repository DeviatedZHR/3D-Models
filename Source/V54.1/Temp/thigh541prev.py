from pathlib import Path
import numpy as np
def unit(x):
 return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-16)
def ease(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def fit(v):
 x,y,z=v.T;ring=(x<0)&(x>-182)&(z>610)&(z<875)
 u=np.c_[x+85,(y+4)*.92];th=np.arctan2(u[:,1],u[:,0]);d=np.linalg.norm(u,axis=1)
 # Two short zones of the previous edge flow, restricted to the viewer-left thigh.
 mix=ease((z-700)/34)*ease((827-z)/21)*ease((20-y)/42)*ease((-32-x)/23)
 patches=1-(1-ease((-x-107)/23))*(1-ease((104+x)/17))
 mix*=patches
 sel=np.flatnonzero(ring&(mix>0.));idx=np.flatnonzero(ring)
 out=np.zeros_like(v);normal=np.zeros_like(v)
 for k in sel:
  a=((th[idx]-th[k]+np.pi)%(np.pi*2)-np.pi)*67;h=z[idx]-z[k]
  w=np.exp(-.5*((a/21.)**2+(h/28.)**2));w*=1/(1+np.sum(w))
  X=np.stack([np.ones(len(idx)),a,h,a*a,a*h,h*h,a**3,a*a*h,a*h*h,h**3],1)
  W=w[:,None]*X;res=np.linalg.solve(W.T@X,W.T@d[idx])
  g,da,dh=res[:3];mat=np.array([1.,.92]);rad=u[k]/d[k]
  # Preserve the two z sections and original bone weights. Sub-mm radial correction only.
  out[k,:2]=np.clip(g-d[k],-.25,.25)*rad/mat*mix[k]
  perp=np.array([-rad[1],rad[0]])
  normal[k,:2]=(rad-perp*da*67/g)*mat;normal[k,2]=-dh
 return out,sel,unit(normal),mix
def apply(s,o):
 import bpy
 ob=o['0972']
 if ob.get('KS541Thigh'):return
 if ob.data.users>1:ob.data=ob.data.copy()
 m=ob.data;n=len(m.vertices)
 assert n==12003 and not m.has_custom_normals
 p=np.array([v.co[:]for v in m.vertices])*1000
 shift,idx,nrm,w=fit(p)
 assert np.max(np.linalg.norm(shift,axis=1))<.3
 for i in idx:
  dv=shift[i]*.001
  if m.shape_keys:
   for key in m.shape_keys.key_blocks:key.data[int(i)].co+=__import__('mathutils').Vector(dv)
  m.vertices[int(i)].co=(p[i]+shift[i])*.001
 m.update()
 normal=np.array([v.normal[:]for v in m.vertices])
 active=np.zeros_like(normal)
 active[idx]=unit((normal*(1-w[:,None])+w[:,None]*nrm)[idx])
 m.normals_split_custom_set_from_vertices(active.tolist())
 m.update()
 ob['KS541Thigh']=int(len(idx));ob.update_tag();bpy.context.view_layer.update()
