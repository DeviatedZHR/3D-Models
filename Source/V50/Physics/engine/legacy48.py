"""Retain authored historical V44 Fit/contact data, solve the live overlay only."""
import numpy as np
from . import build, legacy_input
from .refit import armfit
from .stocking48 import cover
from .surface47 import d
def bake(anim,output):
 blocks,contacts=legacy_input.read(anim)
 from .seam50 import inherit,protect,pairs
 blocks=list(inherit(blocks))
 R,B=build.matrices(anim)
 X={}
 for k in [938,939,959,960]:
  s=build.sel(k);idx=build.ids[s];wt=build.w[s]
  v=build.xyz[s].copy()
  h=np.broadcast_to(v,(673,len(v),3)).copy()
  for ids,vec,unit,a in blocks:
   m=(ids>=s.start)&(ids<s.stop)
   if m.any():h[:,ids[m]-s.start]+=vec[None,m]*(a[:,None,None].astype(float)*unit)
  x=np.concatenate([d.skin(h[i],idx,wt,R[i:i+1],B[i:i+1],build.bind)for i in range(len(h))])
  for row,items in contacts.items():
   for ids,delta in items:
    m=(ids>=s.start)&(ids<s.stop)&~np.isin(ids,pairs[:,0])
    if m.any():x[row,ids[m]-s.start]+=delta[m]*.00001
  X[k]=x
 out=armfit(anim,X);out.update(cover(anim,X))
 protect(out)
 from .guard50 import add
 add(anim,X,out,output.parent/'Anatomy/Delta/legacy.npz')
 from .guard50 import tension
 tension(anim,X,out,output.parent/'Anatomy/Delta/legacy.npz')
 build.packet('pose',X,out,673,output/'legacy-overlay.gz')
 return {'peak_displacement_mm':{k:float(1000*build.length(v).max()) for k,v in out.items()}}
