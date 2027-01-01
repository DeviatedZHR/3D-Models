"""Tailored ridges in rest coordinates (mm). UV splits share a field, all relative keys keep their deltas."""
import numpy as np
from sleeve13 import coords
from core53 import D,json
def sm(u):
 u=np.clip(u,0,1)
 return u*u*(3-2*u)
def update(o,d):
 m=o.data;sk=m.shape_keys
 keep=np.linalg.norm(d,axis=1)>1.e-6
 if not keep.any():return 0
 def put(ar):
  p=coords(ar);p[keep]+=d[keep]
  ar.foreach_set('co',np.ascontiguousarray(p*.001,'f').ravel())
 if sk:
  for key in sk.key_blocks:
   put(key.data)
  sk.update_tag()
 put(m.vertices);m.update();o.update_tag()
 return int(keep.sum())

def gauss(q,s):return np.exp(-(q/s)**2)
def roll(t,w):return gauss(t,w)-.26*gauss(t-w*1.52,w*.9)
def pleat(p,n):
 x,y,z=p.T;u=abs(x);sg=np.sign(x)
 d=np.zeros_like(p);a=np.arctan2(x,-y+5)
 if n in ('0938','0939','0941','0942'):
  b=(u-247)*.679-(z-1189)*.735
  r=(u-247)*.735+(z-1189)*.679
  th=np.arctan2(r+6,-y+10);co=np.cos(th);si=np.sin(th)
  if n in ('0938','0939'):
   # Elbow dart opening on the outside, two pinched ridges nearer the cuff
   f=2.55*roll(b+30-25*si+7*co,14)*(.7+.3*co)+1.98*roll(b-16+21*si-9*co,16)*(.75-.23*co)
   f+=2.4*roll(b-78-14*si+9*co,10)*(.66+.33*co)+1.42*roll(b-99+13*si,8)
   f*=sm((b+92)/38)*sm((119-b)/27)*sm((r+52)/38)
   f*=1-.74*sm((r-4)/20)*sm((60-abs(b-6))/26)
   if n=='0939':f*=1-.95*sm((b-42)/32)*sm((r-11)/25)
  else:
   f=(1.35*roll(b-179-15*si-7*co,9)+1.4*roll(b-200+15*si,8))*sm((b-136)/21)*sm((29-r)/33)*sm((r+66)/25)*sm((45-y)/31)
  d[:,0]=.735*sg*si*f;d[:,1]=-co*f;d[:,2]=.679*si*f
  return d
 sa,ca=np.sin(a),np.cos(a)
 if n=='Dress':
  # Radial tension from the halter, shallow fluting confined to the front panel.
  q=x/(1+.006*np.clip(1408-z,0,75));t=sm((z-1322)/39)*sm((1431-z)/30)*sm((-y-12)/24)
  d[:,1]-=(.86*roll(abs(q)-19,6)+.63*gauss(q+4,7)+.77*roll(abs(q)-33,5))*t
  h=sm((1020-z)/225);front=sm((.66-abs(a))/.31)
  t=a+.00031*(z-795)
  f=(3.3*roll(t+.37,.106)+2.5*roll(t-.14,.118)+1.84*roll(t+.11,.075)+2.6*roll(t-.42,.086))
  f*=front*h
  f+=sm((845-z)/50)*(1.10*roll(z-794-3*np.sin(7*a),6))*front
  d[:,2]-=.95*np.sin(a*14+.7)*front*sm((864-z)/64)
 elif n=='0940':
  # Back fan, split coat fronts. Taper before reaching the waist fittings.
  h=sm((1055-z)/180)
  f=3.55*roll(abs(a)-2.65-.00097*(z-875),.153)+2.4*roll(abs(a)-2.18+.0006*(z-875),.148)
  f+=3.4*roll(abs(a)-1.18-.00095*(z-840),.109)+2.15*roll(abs(a)-1.47+.00038*(z-840),.135)
  f*=h
  f+=1.1*gauss(z-861-16*np.sin(2*a),11)*sm((abs(a)-.91)/.31)
  f*=1-sm((-x-68)/60)*sm((z-914)/32)
 else:
  t=(x-101)-.24*(961-z)
  f=sm((1096-z)/136)*sm((x-61)/40)*(1.38*roll(t-15,12)+.94*roll(t+19,9)+.85*roll(t-49,12))
 d[:,0]+=sa*f;d[:,1]-=ca*f
 return d
def apply(sc,ob,k):
 mult=.55 if k=='P2' else 1.;report={}
 for n in ('Dress','0940','0938','0939','0941','0942','Cascade','Middle','Turn'):
  o=ob[n];p=coords(o.data.vertices);d=pleat(p,n)*mult
  lens=np.linalg.norm(d,axis=1)
  report[n]=dict(count=update(o,d),max_mm=float(lens.max()),mean_mm=float(lens.mean()))
 return report
