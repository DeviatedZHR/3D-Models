import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from side538 import *
ts=list(data('W1',range(154,165)))
def ramp(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
r=ts[0][-1];x,y,z=r.T
w=ramp(x,112,173)*ramp(z,1080,931)*ramp(z,760,860)
def adj(tag,dx,dy,dz):
 for f,p,q,t,u,r in ts:
  if f not in (155,160,162,163):continue
  wgt=w[:,None]*np.array([dx,dy,dz],dtype='f')
  v=p+wgt;S=tree(v,g)
  L=S.overlap(tree(q,t));A=S.overlap(tree(u,h))
  print(tag,f,len(L),len(A),len([(i,j)for i,j in S.overlap(S)if i<j and not set(g[i]).intersection(g[j])]))
for d in [(-13,7,0),(-15,0,0),(-18,0,-4),(-20,7,-7),(-10,5,-8),(-20,8,0),(-14,7,-2),(-14,4,4)]:adj(str(d),*d)
