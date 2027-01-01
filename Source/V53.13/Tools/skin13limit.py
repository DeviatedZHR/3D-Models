import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from skin13fit import *
p=Path(__file__).with_name('skin13gain.npy')
w,l=np.load(p).T
w*=step(1180,1206,z)
np.save(p,np.c_[w,l])
