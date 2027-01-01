import sys
sys.path.insert(0,'../V53.2/Tools')
import raster532 as r
import numpy as np
from pathlib import Path
r.R=Path('Temp')
for k in sys.argv[1:]:
 d=r.load(k if k in ('D','X') else 'R1')
 p=d['v'][0]
 if k not in ('D','X','R1'):p[d['labels']=='0972']=np.load('Temp/arm'+k+'.npy')
 f=r.filt(d,['skin']if k in 'DX' else ['0972'])
 f=f[p[f[:,0],0]>130]
 a=p-[412.73,1.19,1008.58];t=np.radians(24);q=a@np.array([[np.cos(t),0,-np.sin(t)],[0,1,0],[np.sin(t),0,np.cos(t)]])
 r.save(np.hstack([r.render(q,f,angle,172,410,590,(0,0,-60),'clay')for angle in [-60,-10,85,130]]),'armHand'+k,98)
 a=p-[247,10,1189];t=np.radians(43);q=a@np.array([[np.cos(t),0,-np.sin(t)],[0,1,0],[np.sin(t),0,np.cos(t)]])
 r.save(np.hstack([r.render(q,f,angle,480,300,720,(0,0,-80),'clay')for angle in [-60,0,85,170]]),'armElbow'+k,98)

