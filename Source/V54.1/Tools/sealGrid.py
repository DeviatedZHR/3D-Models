from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

def bend(p,low,slope,high,x0,x1):
 x,y,z=p.T;u=np.clip((abs(x)-x0)/(x1-x0),0,1);u=1-u*u*(3-2*u)
 w=np.clip((1532-z)/76,0,1)
 v=p.copy();v[:,2]-=np.clip(.5*(z-low+np.sqrt((z-low)**2+(high)**2)),0,60)*slope*u*w
 return v
def smooth(x):
 q=np.clip(x,0,1);return 3*q*q-2*q*q*q
for i in [37,23,27,33,44,50,53]:
 d=dict(np.load(T/f'sealClash{i}.npz'));h=b16.tree(d['v'],d['f']);body=b16.tree(d['0972'],d['0972f'])
 for low,slope,high,x0,x1 in [(1398,.62,12,123,189)]:
  issues=[]
  n='0937';f=d[n+'f'];p=d[n];Y=p[:,1];z=p[:,2];g=bend(p,low,slope,high,x0,x1);g[5,2]-=1.2
  coat=b16.tree(d['0940'],d['0940f'])
  for y0 in range(-47,-6,3):
   for y1 in range(-16,17,4):
    if y0+10>y1:continue
    v=p+(g-p)*(smooth((Y-y0)/(y1-y0))*smooth((z-1356)/41))[:,None];b=b16.tree(v,f)
    print(i,y0,y1,[len(b16.hits(h,b)),len(b16.hits(body,b)),len(b16.selfcheck(b,f)),len(b16.hits(b,coat))],flush=True)
