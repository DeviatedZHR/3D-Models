from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.append(str(root.parent/'V53.11/FoldStudy/Tools'))
import numpy as np
def step(x,l,h):
 f=np.clip((x-l)/(h-l),0,1)
 return f*f*(3-2*f)
def weights(a,b):
 l=min(a,b);m=max(a,b)
 start=(.65*step(m,.017,.49)+.35*step(l,.05,.305))*step(l,.687,.283)
 mid=step(l,.267,.738)*step(l,1.046,.787)
 pose=step(l,.79,1.071)*step(l,1.372,1.051)
 deep=step(l,1.05,1.368)
 return np.array([start,mid,pose,deep])
