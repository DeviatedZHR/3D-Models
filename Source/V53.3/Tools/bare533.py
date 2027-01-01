"""Full-body neutral light movement review. Include the surface details, omit outline."""
import raster533 as r
import sys,time,numpy as np
from film533 import angle,cv2
from raster533 import U
for k in sys.argv[1:]:
 t=time.time();d=r.load(k);ref=k in ('D','X');out=U.parent/'Review/Film'
 v=np.load((U.parent.parent/'V52.13/Temp' if ref else U)/('film'+k+'.npy'),mmap_mode='r')
 assert np.max(abs(v[d['frames']]-d['v']))<.001
 if not ref:fs=np.load(U/f'tris{k}.npy',mmap_mode='r')

 for j in range(1,171):
  p=v[j];f=d['f'] if ref else fs[j]
  f=f[np.isin(d['labels'],['0972','0973','0010','0538','0539','0422','0423'])[f[:,0]]]
  im=r.render(p,f,angle(j),2070,440,600,(0,0,945),'clay',aa=2)
  assert im[:,:,3].max()==255 and cv2.imwrite(str(out/f'{k}B-{j}.webp'),cv2.cvtColor(im,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,85])
  if j%50==0:print(k,j,round(time.time()-t,1),flush=True)
 print('done',k,flush=True)
