"""V52.3 turn-down collar shaping in local polar coordinates; millimetres."""
from pathlib import Path
import numpy as np, hashlib,json,sys
D=Path(__file__).resolve().parent; R=D.parents[1]
base=R/'V52.2/Shoulder/F2.npz'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(base)=='3aa494ee0327d7cffd1c6e63fd73fd32025e0c7fefeec0a36c7f2e5c31dc212c'
with np.load(base) as a: P={int(k[-4:]):a[k].astype(float)*1000 for k in a.files}
alter=tuple(P)
def sm(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def field(p,j,a=1.,shift=0.,thin=.30,taper=7.,open_=5.,down=1.):
 x,y,z=p.T; u=np.abs(x); sign=np.sign(x)
 y0=18.16638808
 r=np.hypot(u,y0-y)
 t=np.rad2deg(np.arctan2(y0-y,u))
 mix=sm(t,12,43); asym=sm(-x,0,100)
 # The same continuous field acts on all touching panels and seam anchors.
 cap=sm(y,93,47)*sm(u,26,65)*sm(r,225,178)*sm(z,1321,1353)
 # Hold the narrow patch on the metal-loop side to avoid folding it back into the sleeve.
 patch=sm(np.sqrt(((x+151.)/10.)**2+((y+12.)/25.)**2+((z-1345.)/14.)**2),1.3,2.2)
 cap*=patch
 mid=147.+asym*7.+shift-21.*mix
 # Ease the roll into the cap, concentrating the largest changes at the outside edge.
 dr=(mid-r)*(.203*(1-mix)+.095*mix)+mix*open_*sm(z,1334-10*asym,1360-10*asym)
 # Recut the shoulder profile around the upper sleeve, feather toward the front clasp.
 s=(1362.-5.*asym)-.32*(r-mid)
 shoulder=thin*(s-z)-down
 front=-taper*sm(z,1332.-10*asym,1360.-10*asym)
 dz=shoulder*(1.-mix)+front*mix
 vec=np.stack([x/np.maximum(r,1)*dr,(y-y0)/np.maximum(r,1)*dr,dz],1)
 return p+a*cap[:,None]*vec
def warp(p,j,a=1.,**kwargs):
 q=field(p,j,a,**kwargs)
 # The small metal loop moves as a rigid object. The other two decorations retain F2.
 if j in (0,954,958):
  q=p+a*np.array([1.33,-.23,.82]) if j==958 else p
 return q
def make(a,**kw):return {i:(warp(p,i,a,**kw)*.001).astype('<f4')for i,p in P.items()}
params={'G1':.60,'G2':1.,'G3':1.25}
def save():
 for key,a in params.items():
  path=D/(key+'.npz')
  if path.exists():raise FileExistsError(path)
  q=make(a)
  np.savez_compressed(path,**{f'Game_{i:04d}':v for i,v in q.items()})
if __name__=='__main__':save()
