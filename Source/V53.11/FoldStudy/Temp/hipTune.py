from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[2];T=P/'Temp';H=P/'FoldStudy';U=H/'Temp'
def h(a,b,t):
 v=np.clip((t-a)/(b-a),0.,1.)
 return v*v*(3-2*v)
def compute(n):
 d=np.load(T/('bodyJ'+n+'.npz'))
 x,y,z=d['rest'].T;x=abs(x)
 u,v,w=d['p160'].T
 knots=[690,725,772,795,810,825,840,860,875,900,920,937,949,962,978,990,1012,1032,1040,1051,1060,1070,1088,1105,1130]
 sy=[0,0,0,0,0,-.1,-.6,-1,-1,-2,-2,-2.5,-3.5,-8,-19,-29,-39,-40,-38,-32,-24,-15,-4,-1,0]
 sz=[0,1,4,3,5,14.1,23.1,29.2,33,34,30,24,22,22,22,21,19,15,12,9,7,5,2,0,0]
 dy=np.interp(z,knots,sy)
 dz=np.interp(z,knots,sz)
 if n=='0973':
  dy+=np.interp(z,[895,915,931,950,971,990,1012],[0,-1,-2,-3,-1,-1,-1.5])
  dz+=np.interp(z,[895,915,931,950,971,990,1012],[0,0,.1,-.6,-2.1,-2.3,-2.3])
 fine=h(35,66,x)*h(103,76,x)
 dz+=fine*np.interp(z,[853,875,895,912,924,937,949,962,978,990,1012,1032,1050],[0,.1,1.9,1.45,.8,.3,.1,0.,-.15,-1.2,-2.,-1.2,0])
 dy+=fine*np.interp(z,[915,950,970,989,1018],[0,0,0,-.8,0])
 if n=="0973":dz+=fine*np.interp(z,[910,924,937,948,960],[0,.55,.45,.15,0])
 m=(h(5,70,x)+(1.-h(5,70,x))*h(918,1001,z))*h(151,88,x)*h(-7,-57,y)
 delta=np.stack([np.zeros(len(y)),dy*m,dz*m],1)
 return np.einsum('ijk,ik->ij',np.linalg.inv(d['J160']),delta)
if __name__=='__main__':
 np.savez_compressed(Path(__file__).with_name('hipTune.npz'),body=compute('0972'),short=compute('0973'))
