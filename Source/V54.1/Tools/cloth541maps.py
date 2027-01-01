"""Original periodic tangent-space yarn data. Parameters are linear, normals are +Y."""
import numpy as np,struct,zlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def save(name,p):
 def ck(typ,v):
  return struct.pack('>I',len(v))+typ+v+struct.pack('>I',zlib.crc32(typ+v)&0xffffffff)
 assert np.isfinite(p).all()
 p=np.clip(p*255+.5,0,255).astype(np.uint8)
 h,w,c=p.shape
 raw=np.zeros((h,3*w+1),np.uint8);raw[:,1:]=p[::-1].reshape(h,-1)
 (R/'Textures/Cloth'/name).write_bytes(b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ck(b'IDAT',zlib.compress(raw.tobytes(),5))+ck(b'IEND',b''))
def weave(name):
 n=1024
 satin=name=='Pearl'
 v,u=np.mgrid[:n,:n].astype('f')/n
 pi=np.pi
 # 64 strands per repeat, slight periodic drift and twisting filaments.
 x=64*u+.035*np.sin(2*pi*(4*v+2*u))+.024*np.sin(2*pi*(13*v-u))
 y=64*v+.04*np.cos(2*pi*(3*u-2*v))+.03*np.cos(2*pi*(11*u+v))
 a=np.floor(x);b=np.floor(y)
 p=x-a-.5;q=y-b-.5
 warp=np.maximum(np.cos(pi*p),0)**.77;weft=np.maximum(np.cos(pi*q),0)**.77
 fil1=.024*np.sin(2*pi*(3*x+9*v))+.012*np.cos(2*pi*(6*x-7*v))
 fil2=.024*np.cos(2*pi*(4*y-11*u))+.012*np.cos(2*pi*(6*y+5*u))
 if satin:top=((a+3*b)%8<1)
 else:top=((np.abs(a%16-8)+b)%4<2)
 a1=warp*(1+fil1);a2=weft*(1+fil2)
 height=np.where(top,a1+.15*a2,a2+.15*a1)
 height=(height+.29*np.minimum(a1,a2))*(.93+.045*np.cos(2*pi*(9*u+2*v))+.025*np.sin(2*pi*(5*v+3*u)))
 from scipy.ndimage import gaussian_filter
 height=gaussian_filter(height,1.15,mode='wrap')
 top=gaussian_filter(top.astype('f'),1.65,mode='wrap')
 # Preserve area average, leave headroom in the roughness and diffuse channels.
 power=2.8 if satin else 3.65
 dx=(np.roll(height,1,1)-np.roll(height,-1,1))*power
 dy=(np.roll(height,1,0)-np.roll(height,-1,0))*power
 nn=np.stack([dx,dy,np.ones_like(dx)],2);nn/=np.linalg.norm(nn,axis=2)[:,:,None]
 save(name+'_NormalGL.png',nn*.5+.5)
 rough=(.482 if satin else .632)-.12*(height-height.mean())+.045*(weft-warp)
 param=np.stack([.5+(.62 if satin else .69)*(height-height.mean()),rough,(.74*top+.13)*.8+.1],2)
 save(name+'_Yarn.png',param)

import json
from scipy import ndimage
def bake(k):
 name='Pearl'if k=='Dress'else'Indigo'
 d=np.load(R/'Temp'/f'cloth_{k}.npz');out=np.load(R/'Temp'/f'clothUV_{k}.npz')
 p=d['p'][d['li']];f=d['idx'];tris=out['uv'][f];res=int(out['res'])
 # Barycentric migration of standing height, independent of future deformation.
 zmap=np.zeros((res,res),'f')
 for xyz,tex in zip(p[f],tris*res-.5):
  ij=np.maximum(0,np.ceil(tex.min(0)).astype(int));end=np.minimum(res-1,np.floor(tex.max(0)).astype(int))
  if np.any(ij>end):continue
  i,j=ij;ex,ey=end
  x=np.arange(i,ex+1)-tex[0,0];y=np.arange(j,ey+1)[:,None]-tex[0,1]
  a,b=tex[1:]-tex[0];det=a[0]*b[1]-a[1]*b[0]
  w1=(x*b[1]-y*b[0])/det;w2=(a[0]*y-a[1]*x)/det
  take=(w1>=0)&(w2>=0)&((w1+w2)<=1)
  values=xyz[0,2]+w1*(xyz[1,2]-xyz[0,2])+w2*(xyz[2,2]-xyz[0,2])
  zmap[j:ey+1,i:ex+1][take]=values[take]
 idx=ndimage.distance_transform_edt(zmap==0,return_indices=True,return_distances=False)
 z=zmap[tuple(idx)]
 def smooth(q):
  q=np.clip(q,0,1);return q*q*(3-2*q)
 top=smooth((z-1100)/90)
 hem=1-smooth((z-(802 if k=='Dress' else 826))/60)
 waist=np.exp(-((z-1085)/67)**2)
 save(name+'_Tailor.png',np.stack([top,hem,waist],2))

if __name__=='__main__':
 (R/'Textures/Cloth').mkdir(exist_ok=True)
 for name in ['Indigo','Pearl']:weave(name)
 for k in ['0940','Dress']:bake(k)

