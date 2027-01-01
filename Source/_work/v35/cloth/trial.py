import sys,runpy,os
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from survey import *
skin=[(n,tree(f[n],f[n+'_F']))for n in j['names'][0]+j['names'][1]]
def soft(t):
 t=t.clip(0.,1.);return t*t*(3-2*t)
def shape(X,params):
 Y=[]
 for i,Q in enumerate(X):
  y=Q.copy().astype(float);x,v,z=y.copy().T;xx=abs(x);a=soft
  if i==9:
   y[:,0]+=params[0]*a((z-1030)/85)
  if i==11:
   y[:,1]+=params[1]*a((z-1140)/87)*a((-v-48)/44)*a((86-xx)/32)
  if i==15:
   y[:,1]-=params[2]*a((z-1120)/118)
  if i==13:
   y[:,1]-=params[3]*a((z-1240)/53)
  if i==12:
   y[:,0]-=params[12]*np.sign(x)*a((xx-70)/37)*a((-v-10)/17)
   y[:,1]-=params[4]*a((z-1310)/25)*a((-v-4)/43)
   y[:,1]+=params[5]*a((1374-z)/61)*a((-v-15)/47)
   y[:,2]-=params[6]*a((xx-72)/47)
  if i==3:
   y[:,2]+=params[7]*a((xx-77)/57)
   y[:,1]+=params[8]*a((v-24)/52)*a((z-1205)/90)
   y[:,1]-=params[9]*a((-v-27)/52)*a((1360-z)/53)
  if i==6:
   y[:,1]+=params[11]*a((-v-68)/30)*a((z-1255)/28)*a((1336-z)/27)
   y[:,0]-=params[10]*np.sign(x)*a((xx-55)/45)*a((z-1140)/95)
  Y.append(y)
 return Y
def check(Y):
 A=audit(Y,F)
 for i,U in enumerate(Y):
  r=tree(U,F[i])
  for name,b in skin:
   t=r.overlap(b)
   if len(t)>0:print(i,name,len(t))
 return {(a,b):len(t)for (a,b),t in A.items() if a!=b}
par=[9,7,9,3,0,9,8,6,8,4,5]
if __name__=='__main__':
 for i in [0,1,2,3]:
  par=np.array([9,7,9,3,0,9,8,6,8,4,5])*(i*.45+.35)
  Y=shape(X,par);print(i,check(Y))

