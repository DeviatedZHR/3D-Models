import sys
sys.path[:0]=['D:/model/V53.2/Tools','D:/model/V53.1/Tools']
from core531 import *
from sleeve12 import spin,points,mesh,frame
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='Q1');activate(sc,1);ob=ids(sc)
o=ob['0940'];m=o.data

import ease532
import hits531 as hit
from stretch531 import groups,length
from mathutils.bvhtree import BVHTree
from pathlib import Path
tmp=Path('D:/model/V53.2/Temp')
d=np.load(U/'Q1.npz');s,lab,first=groups(d,True)
a=lab=='0940';p=d['v'][1,a]
e=d['edge'][a[d['edge'][:,0]]]-first['0940'];el=length(p[e[:,0]]-p[e[:,1]])
film=np.load(U/'filmQ1.npy',mmap_mode='r');faces=np.load(U/'trisQ1.npy',mmap_mode='r');ix=lab[d['f'][:,0]]=='0940'
hit.parts={k:u for k,u in hit.parts.items() if '0940' in u}
print('apply',ease532.apply(sc,ob))
def run(j):
 frame(sc,j);mod=mesh(o);mod.calc_loop_triangles()
 q=points(mod);tri=np.empty((len(mod.loop_triangles),3),'i');mod.loop_triangles.foreach_get('vertices',tri.ravel())
 v=film[j].copy();v[a]=q
 f=faces[j].copy();f[ix]=tri+first['0940']
 z=hit.sample(v,hit.faces(d,f))
 z={k:u for k,u in z.items() if u}
 ratio=length(q[e[:,0]]-q[e[:,1]])/np.maximum(.001,el)
 for group in ['fold18','upper','axilla']:
  b=s[group];lt=length(v[b[:,0]]-v[b[:,1]])/length(film[1,b[:,0]]-film[1,b[:,1]]);z[group]=round(float(np.percentile(lt,95)if group=='upper' else lt.max()),4)
 ratio0=length(film[j,a][e[:,0]]-film[j,a][e[:,1]])/np.maximum(.001,el)
 bad=np.flatnonzero((el>2)&(ratio>=2)&(ratio0<2))
 if len(bad):z['high']=e[bad].tolist()[:4]
 if j in [13,25,37]:
  np.savez(tmp/f'ease{j}.npz',q=q,t=tri)
 if j<74:triangles.append(tri)
 print(j,z,flush=True)
A=[];triangles=[]
for j in (range(1,171)if 'all' in args else [13,25,37,9,16,30,43,85,90,117,120,130,140,150,160]):
 run(j)
 if j<74:A.append(points(mesh(o)))
if "all" in args:np.savez(tmp/"easeFull.npz",v=A,f=triangles)
