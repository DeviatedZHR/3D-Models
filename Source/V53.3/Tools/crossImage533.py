import raster533 as r
import numpy as np
for k in ('S0','S1'):
 d=r.load(k); lab=d['labels']
 for typ in ('cross','elbow'):
  for j in range(11):
   with np.load(r.U/f'{typ}{k}_{j}.npz')as dd:
    p=dd['v']; f=dd['f'];f=f[lab[f[:,0]]!='0012']
    r.save(r.render(p,f,0,575,840,700,(0,-60,1250),'clay'),f'{k}-{typ}{j}',94)
    print(k,typ,j,flush=True)
