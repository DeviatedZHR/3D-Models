from pathlib import Path
from shell import *
sys.path.insert(0,str(ROOT.parent/'V53.3/Tools'))
import raster533 as r
r.R=ROOT/'Temp'
def display(p,f,base='try'):
 for i,ang in enumerate([0,38,93,180,142]):
  img=r.render(p.astype('f'),f.astype('i'),ang,345,820,660,(0,-39,1260),'clay',aa=2)
  r.save(img,base+str(i),96)
if __name__=='__main__':
 d=np.load(ROOT/'Temp/chest.npz');p=np.vstack([q,d['v']]);F=np.vstack([G,d['t']]);display(p,weld(p,F,9)[0])
