"""A local orbit-free LOD experiment on the linear yarn brightness signal.
Actual A1 and B1 charts and maps, the same 384 triangle centers in both.
No denoiser, cast shadow or animation. Pixel quadrature extends the local
Jacobian across the sample square, with no seam or occlusion assumptions.
"""
import sys,json,numpy as np
from pathlib import Path
from scipy.ndimage import map_coordinates
import cv2
R=Path(__file__).resolve().parents[1];A=R.parent/'V54'
def rgb(path):
 buf=np.fromfile(path,'u1')
 return cv2.imdecode(buf,cv2.IMREAD_COLOR)[::-1,:,::-1].astype('f')/255
def phase(k):
 satin=k=='Dress';name='Pearl'if satin else'Indigo'
 old=np.load(A/'Temp'/f'{k}.npz');f=old['idx'];p=old['p'][old['li']][f]
 a,b,c=p.transpose(1,0,2);n=np.cross(b-a,c-a)
 area=np.linalg.norm(n,axis=1)/2;direct=np.abs(n[:,1])/(2*area)
 keep=(n[:,1]<0)&(direct>.56)&(p.mean(1)[:,2]>1080)&(p.mean(1)[:,2]<1330)&(area>1.)
 pool=np.flatnonzero(keep)
 take=np.random.default_rng(541).choice(pool,size=384,p=abs(n[pool,1])/abs(n[pool,1]).sum(),replace=True)
 p=p[take];f=f[take]
 tforms=p[:,:,::2]
 diff=tforms[:,1:]-tforms[:,0:1]
 result={'camera':'front','pool':len(pool),'samples':384,'minimum_normal_dot':.56,'iterations':12,'pixel_box_quadrature':64}
 for tag in ['A1','B1']:
  orig=tag=='A1';textures=A/'Textures'if orig else R/'Textures/Cloth'
  if orig:
   stats=json.loads((A/'Audit/packing.json').read_text())[k];ppm=stats['pixel_per_mm'];v=np.load(A/'Temp'/(k+'_atlas.npy'))
   pitch=(50 if satin else 67)/64
   gain=.23 if satin else .31;power=.24;order=1
  else:
   stats=np.load(R/'Temp'/('clothUV_'+k+'.npz'));v=stats['uv'];ppm=float(stats['ppm'])
   pitch=.62 if satin else .81
   gain=.189 if satin else .27;power=.13;order=3
  tri=v[f];q=tri.mean(1)
  if not orig:tri=np.load(R/'Tools/fitWeave.npz' if k=='0940' and bool(np.load(R/'Temp/clothFormal_0940.npz').get('chest_fit',False)) else R/'Temp'/f'clothFlow_{k}.npz')['attribute'][f][:,:,:2].astype('d')
  qgrain=tri.mean(1)
  dv=tri[:,1:]-tri[:,0:1]
  jac=np.linalg.inv(diff)@dv
  image=rgb(textures/(name+'_Yarn.png'))
  signals=((image[:,:,0]-.5)+(image[:,:,2]-.5)*power)*gain
  mask=rgb(textures/(name+'_Tailor.png'))
  coeff=mask.dot([.12,.25 if orig else .23,-.14])+(.82 if orig else .83)
  m=map_coordinates(coeff,q[:,::-1].T*2048-.5,order=order,mode='nearest',prefilter=False)
  scale=2048/ppm/(pitch*64)
  result[tag]=dict(pitch_mm=pitch)
  for width,res in [(2070,660),(1790,1200),(420,1000),(133,1000)]:
   # Projected yarn pitch. Apply the same 5th-order smoothstep as the B1 node.
   x=np.clip((direct[take]*pitch*res/width-.68)/(3.35-.68),0,1)
   amplitude=m if orig else m*(.027+.973*x**3*(x*(6*x-15)+10))
   pix=(np.arange(8)+.5)/8-.5
   quad=np.stack(np.meshgrid(pix,pix),-1).reshape(-1,2)
   offsets=np.vstack([np.zeros((1,2)),quad])
   off=(offsets[None]+np.linspace(-.5,.5,12)[:,None,None]*np.array([1.,0.])[None,None])*width/res
   r=(qgrain[:,None,None]+np.einsum('ntj,ijk->intk',off,jac))*scale*1024-.5
   val=map_coordinates(signals,np.moveaxis(r[:,:,:,::-1],-1,0),order=order,mode='grid-wrap',prefilter=False)*amplitude[:,None,None]
   err=val[:,:,0]-val[:,:,1:].mean(2)
   err-=err.mean(1,keepdims=True)
   result[tag][f'{width}mm_{res}px']=dict(phase_rms_percent=float(100*np.sqrt((err**2).mean())),phase_abs_p95_percent=float(100*np.percentile(abs(err),95)),filtered_yarn_std_percent=float(100*np.std(val[:,:,1:].mean(2))))
 return result
data={'method':'F171 local front-face texture-signal test, not rendered pixels. Matched A1/B1 sample IDs, probability proportional to projected area. Orthographic, no shading or AA. For each 1 pixel horizontal sweep take 12 phases; subtract the 8x8 box-integrated prediction from point brightness, remove each point temporal mean. Report RMS of the remaining error as percentage of unit linear multiplier. Local affine tangent extrapolation may cross a seam or edge. Uses linear A1 and cubic B-spline B1, no mipmapping or occlusion, unchanged F171 geometry as comparison basis.'}
for k in ['Dress','0940']:data[k]=phase(k)
print(json.dumps(data,indent=1));(R/'Audit/cloth541phase.json').write_text(json.dumps(data,indent=1),'utf8')
