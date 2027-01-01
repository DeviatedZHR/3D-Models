from pathlib import Path
import numpy as np,sys
from mathutils.bvhtree import BVHTree as BV
R=Path(__file__).resolve().parents[2]
s=np.load(R/'V53.3/Temp/refsX.npz')
def tree(p,t):
 a,i=np.unique(t.ravel(),return_inverse=True)
 return BV.FromPolygons(p[a].tolist(),i.reshape(-1,3).tolist(),all_triangles=True)
def count(p,t):
 S=tree(p,t)
 return sum(1 for i,j in S.overlap(S)if i<j and not set(t[i]).intersection(t[j]) and np.linalg.norm(p[t[i],None]-p[t[j]],axis=2).min()>.0005)
def filtert(p,t):
 return t[(p[t,2].min(1)>355)&(p[t,2].max(1)<790)&(p[t,0].min(1)>0)]
tr=filtert(s['v'][0],s['f'])
tr=tr[s['part'][tr[:,0]]==9]
for f in [0,140,150,160]:print('source',f,count(s['v'][list(s['frames']).index(f)],tr))
a=np.load(R/'V53.9/Temp/kneeold.npz');b=np.load(R/'V53.9/Temp/kneeraw.npz')
p,q,u,v=a['v'],b['v'],a['socks'],b['socks']
st=a['st'];tr=np.load(R/'V53.4/Temp/result.npz')['f'];tr=filtert(p[0],tr)
data=np.load(R/'V53.9/Temp/kneef2.npz');P=data['v'];U=data['socks']
for f in [156,160]:
 pp=P[list(data["frames"]).index(f)];uu=U[list(data["frames"]).index(f)]
 print(pp[[2160,2166,2196,2194,2198,2515,2512,2506,2501,2496]].round()); t=tree(pp,tr);u=tree(uu,st);k=t.overlap(u)
 print('hits',k)
 for i,j in k[:1]:print(tr[i],st[j],p[0,tr[i]].round(),a['socks'][0,st[j]].round(),pp[tr[i]].round(),uu[st[j]].round())

 for h in np.linspace(-.4,.4,9):
  print(h,len(t.overlap(tree(uu+h*(v[list(data["frames"]).index(f)]-a['socks'][list(data["frames"]).index(f)]),st))))
