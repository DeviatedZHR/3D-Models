from pathlib import Path
import sys,numpy as np
sys.path.insert(0,'V53.5/Tools')
import kit535 as k
s=np.load('V53.10/Temp/X1.npy',mmap_mode='r')
w=s[:,94683:94683+12003].astype(float)
u=s[:,94683+12003:].astype(float)
t=k.T
x,y,z=w[0].T
d=np.load('V53.10/Temp/poseX.npz')
J=d['joints'].astype(float)
a,b,c=J[160,19:22]
unit=lambda v:v/np.linalg.norm(v)
fold=lambda G:np.stack(([1,0,0],unit(unit(G[0]-G[1])+unit(G[2]-G[1])),unit(unit(G[0]-G[1])-unit(G[2]-G[1]))),axis=1)
axes=lambda f:(w[f]-J[f,20])@fold(J[f,19:22])

def qhit(v,tt,x,y):
 a,b,c=v[tt].transpose(1,0,2);b=b-a;c=c-a
 den=b[:,0]*c[:,1]-b[:,1]*c[:,0];den[abs(den)<1.e-9]=np.nan
 al=((x-a[:,0])*c[:,1]-(y-a[:,1])*c[:,0])/den
 be=((y-a[:,1])*b[:,0]-(x-a[:,0])*b[:,1])/den
 ii=(al>=-1e-8)&(be>=-1e-8)&(al+be<=1+1e-8)
 return (a[:,2]+al*b[:,2]+be*c[:,2])[ii],(w[0,tt[ii],2].mean(1))
knees=t[(w[0,t,2].min(1)>400)&(w[0,t,2].max(1)<710)]
def measure(p,f):
 v=(p-J[f,20])@fold(J[f,19:22])
 line=[]
 for d in (45,50,55,60,65,70,75):
  u,q=qhit(v,knees,0,d)
  a=u[(q<563)&(u>-55)&(u<55)];b=u[(q>=563)&(u>-55)&(u<55)]
  line.append(b.min()-a.max()if len(b)and len(a)else np.nan)
 return np.round(line,2)
def root(p,tt):
 for x in [30,45,60,76]:
  L=[]
  for y in [-105,-85,-74,-65,-54,-44,-34,-24,-10,0,15]:
   g,z=qhit(p-J[160,19]*np.array([0,1,1]),tt,x,y)
   L.append(round(g.min(),1)if len(g)else None)
  print(x,L)
for nm in sys.argv[1:]:
 dfile=np.load('V53.11/Temp/bodyTest'+nm+'.npz')
 for f in [150,151,152,153,154,155,156,160,163,164]:
  p=dfile['b'+str(f)]
  print(nm,f,measure(p,f))
 root(dfile['b160'],t)
 r=np.load('V53.5/Temp/shorts.npz')['f'];s=dfile['s160']
 def lens(v,t):return np.linalg.norm(v[t]-v[np.roll(t,1,axis=1)],axis=2)
 for v,g,tt in [(dfile['b160'],w[0],knees),(s,u[0],r),(dfile['b160'],w[0],t[(w[0,t,2].min(1)>810)&(w[0,t,2].max(1)<1020)])]:
  h=lens(v,tt)/np.maximum(1e-6,lens(g,tt))
  print(np.percentile(h,[0,1,50,99,100]))
