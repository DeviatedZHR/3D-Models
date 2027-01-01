"""Velocity-aware guard against finger flanks overdriving steep dress folds."""
from pathlib import Path
import runpy,numpy as np
p=Path(__file__).parent
def conservative(q):
 q=q.copy()
 z=q[:,:,2];speed=np.maximum(-np.gradient(z,axis=0),0.)
 # Cap downward velocity correction using the sampled slope only. At rest, leave the normal target unchanged.
 def ss(y):a=np.clip(y,0.,1.);return a*a*(3-2*a)
 pad=ss((-z-.09)/1.5)*ss((speed-.15)/.75)*1.24
 pad=runpy.run_path(str(p/'solve.py'))['shift'](pad)
 q[:,:,2]+=np.minimum(pad,np.maximum(0.,-z))
 return q
if __name__=='__main__':
 q=conservative(np.load(p/'settle.npz')['q']);np.savez(p/'soft.npz',q=q)
