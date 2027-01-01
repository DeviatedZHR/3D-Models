from pathlib import Path
import numpy as np,sys
P=Path(__file__).resolve().parents[1]
U=P/'Temp'
V=P.parent/'V53.10'/'Temp'
J=np.load(V/'poseX.npz')['joints'].astype(float)
D={n:dict(np.load(U/('bodyJ'+n+'.npz')))for n in ['0972','0973']}
def h(a,b,t):
 v=np.clip((t-a)/(b-a),0.,1.)
 return v*v*(3-2*v)
def unit(x):return x/np.linalg.norm(x)
def local(f):
 a,b,c=J[f,19:22]
 return np.stack([[1,0,0],unit(unit(a-b)+unit(c-b)),unit(unit(a-b)-unit(c-b))],1)
def convert(n,f,d):
 return np.einsum('ijk,ik->ij',np.linalg.inv(D[n]['J'+str(f)]),d)
def hip(n):
 raw=D[n]['rest'];x,y,z=raw.T;x=abs(x)
 X,Y,Z=D[n]['p160'].T
 X=abs(X);Y=Y-J[160,19,1];Z=Z-J[160,19,2]
 # Shape from gluteal fold through ischial contact, not a global scale.
 mask=h(735,814,z)*h(966,905,z)*h(5.,44.,y)*h(144,107,x)
 mask*=h(-14,-55,Z)*h(37,-22,Y)*h(-169,-111,Y)
 fall=h(-140,-75,Y)*h(1,-59,Y)
 side=h(5,34,X)*h(121,74,X)
 target=np.interp(X,[0,12,24,30,45,58,75,93,115,142],[58,70,83,88,96,99,101.8,101.5,94,79])
 target+=np.interp(Y,[-180,-155,-75,-35,-15,0,35],[2,0,-1.,1.4,0,-5,-18])
 if n=='0973':target+=4.2
 dz=np.clip(-target-Z,-14.,5.)
 dz*=mask*(.22+.64*side+.14*fall)
 shift=np.column_stack((np.zeros(len(x)),np.zeros(len(x)),dz))
 return convert(n,160,shift)
def knee(f):
 n='0972';v=D[n]['rest'];x,y,z=v.T
 p=D[n]['p'+str(f)]
 M=local(f)
 ll=(p-J[f,20])@M
 g=h(14.,51.,y)*h(29.,66.,abs(x))*h(125.,93.,abs(x))
 if f==150:
  knots=[457,478,493,504,515,525,539,551,561,570,580,590,599,607,619,635,652,675,690]
  disp=[0,0,3,8.2,8.1,13.25,12.9,10.,8.1,6.1,3.8,1.35,-1.98,-5.6,-6.4,-4.2,-1.8,0,0]
 else:
  knots=[470,483,496,515,525,539,551,561,570,580,590,599,607,619,635,652,675]
  disp=[0,0,1.5,4.4,4.9,4.32,3.7,2.9,2.1,1.04,-.12,-.53,-1.2,-1.56,-.44,-.08,0.]
 amount=g*(h(495,519,z) if f==150 else h(509,525,z))*np.interp(z,knots,disp)
 d=amount[:,None]*M[:,2]
 return convert(n,f,d)
if __name__=='__main__':
 np.savez(P/'Tools/body5311.npz',hip=hip('0972'),short=hip('0973'),bend=knee(150),closed=knee(160))
