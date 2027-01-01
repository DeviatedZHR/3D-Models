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
 (R/'Textures'/name).write_bytes(b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ck(b'IDAT',zlib.compress(raw.tobytes(),5))+ck(b'IEND',b''))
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
 # Preserve area average, leave headroom in the roughness and diffuse channels.
 power=3.0 if satin else 4.1
 dx=(np.roll(height,1,1)-np.roll(height,-1,1))*power
 dy=(np.roll(height,1,0)-np.roll(height,-1,0))*power
 nn=np.stack([dx,dy,np.ones_like(dx)],2);nn/=np.linalg.norm(nn,axis=2)[:,:,None]
 save(name+'_NormalGL.png',nn*.5+.5)
 rough=(.482 if satin else .632)-.12*(height-height.mean())+.045*(weft-warp)
 param=np.stack([.5+(.62 if satin else .69)*(height-height.mean()),rough,np.where(top,.87,.13)*.8+.1],2)
 save(name+'_Yarn.png',param)
if __name__=='__main__':
 for k in ['Pearl','Indigo']:weave(k)
