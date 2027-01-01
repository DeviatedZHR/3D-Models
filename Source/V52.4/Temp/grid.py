import numpy as np
q=np.load("V52.4/Temp/AG2.npz")
def sample(n):
 p=q[n+'p'];f=q[n+'f'];v=p[f]
 v=v[(v[:,:,0].min(1)<155)&(v[:,:,0].max(1)>-105)&(v[:,:,2].max(1)>1050)&(v[:,:,2].min(1)<1400)]
 return v
def grid(ns):
 v=np.vstack([sample(n)for n in ns])
 a,b,c=v.transpose(1,0,2)
 u=b-a;w=c-a;d=u[:,0]*w[:,2]-u[:,2]*w[:,0];d[d==0]=1e-6
 def y(x,z):
  i=((x-a[:,0])*w[:,2]-(z-a[:,2])*w[:,0])/d
  j=(-(x-a[:,0])*u[:,2]+(z-a[:,2])*u[:,0])/d
  return min(0,np.min((a[:,1]+i*u[:,1]+j*w[:,1])[(i>=0)&(j>=0)&(i+j<=1)],initial=0))
 print('xxxx',*[str(x).rjust(4) for x in range(-80,151,10)])
 for z in list(range(1380,1200,-10))+list(range(1200,1050,-20)): print(z,*[str(int(-y(x,z))).rjust(4)for x in range(-80,151,10)])
grid('0937 0940 Dress 0952 0953 0972'.split())
grid(['0957','0969'])
