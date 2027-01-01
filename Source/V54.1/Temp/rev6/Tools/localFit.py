from pathlib import Path
import numpy as np
r=Path(__file__).resolve().parents[1]
files=[np.load(r/'Temp'/(x+'_coat.npz'))for x in ('A1','B1')]
a,b=[x['p']for x in files];p=a[171];x,y,z=p.T;x=abs(x)
t=files[0]['f'][171];t=t[t.sum(1)>0]
def sat(x):
 x=np.clip(x,0,1);return (x*x*(3-2*x))
def norm(a):return np.linalg.norm(a,axis=-1)
def masks():
 x,y,z=p[t].mean(1).T;x=abs(x)
 return [(x<97)&(y<-73)&(z>1150)&(z<1320),(x>=85)&(x<135)&(y>=-73)&(y<5)&(z>1130)&(z<1295),(x<83)&(y<-35)&(z>1070)&(z<1150),(x<100)&(y>5)&(z>1130)&(z<1345)]
m=masks();es=[]
for i in m:
 q=t[i];w=norm(np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]]));e,h=np.unique(np.sort(np.stack((q,np.roll(q,1,axis=1)),2).reshape(-1,2),axis=1),axis=0,return_inverse=True)
 le=norm(p[e[:,0]]-p[e[:,1]]);es.append((e,le,h.reshape(-1,3),w))
def test(f):
 v=a[37]+(b[37]-a[37])*f[:,None]
 out=[]
 for e,le,h,w in es:
  v1=norm(v[e[:,0]]-v[e[:,1]])/np.maximum(le,.01);u=np.where(le>1,v1,0)
  out.extend([np.percentile(v1[le>1],95),100*w[u[h].max(1)>1.2].sum()/w.sum()])
 return np.round(out,4)
F=np.load(r/'Tools/flow541.npz')
print('A1',test(x*0),'B1',test(x*0+1))
res=[]
for zz in range(1095,1180,10):
 for yy in range(-62,35,10):
  for fac in (0,.25,.5,.75):
   w=1-(1-fac)*sat((y-yy+15)/30)*sat((20-y)/24)
   w=w*sat((z-zz)/30);s=test(w)
   if s[0]>1.3261 or s[2]>2.064 or s[5]>7.68:continue
   res.append((round(s[3]+s[7]+40*s[2]+25*s[6]+25*s[0],3),zz,yy,fac,s))
for row in sorted(res)[:5]:print(row)

