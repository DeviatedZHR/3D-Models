from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from rig import *
load(src)
im=B.images['31 · Material_upper_body']
p=np.zeros(4096*4096*4,'f')
im.pixels.foreach_get(p);p=p.reshape(4096,4096,4)
for rx,ry in [(range(120,380,20),range(1800,1990,20)),(range(1080,1300,20),range(3760,3960,20))]:
 print('uv',*rx)
 for y in ry:print(y,*['%02d/%02d/%02d'%tuple(((p[y,x,:3]**.454)*255).astype(int))for x in rx])
