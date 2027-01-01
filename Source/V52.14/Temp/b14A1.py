import sys
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()/'Tools'))
from core14 import *
import body14
import hits13 as h
sc=source()['U1'];activate(sc,0);ob=ids(sc)
from sleeve12 import mesh,points
print('before',np.max(abs(points(mesh(ob['0972']))-body14._source(False)[0])),np.max(abs(body14._base(ob['0972'])-body14._source(False)[0])),flush=True)
t=body14.apply(sc,ob,'A1')
print(t,flush=True)
p,_,j,_=body14._source(False)
v=points(mesh(ob['0972']))
m=np.linalg.norm(v-p,axis=1)>.005
print('affected bounds',m.sum(),v[m].min(0),v[m].max(0),flush=True)
arm=rigof(sc)
groups={};vg=ob['0972'].vertex_groups
for idx in np.where(m)[0]:
 for w in ob['0972'].data.vertices[idx].groups:
  name=vg[w.group].name
  if w.weight>.1 and name.startswith('DEF-'):groups[name]=groups.get(name,0)+1
print('bone groups',groups)
for side in 'LR':
 dx,idx,u,base,target,r=body14._wrap(side)
 delta=(v-p)[idx]@r[:,:2]
 mask=(u>120)&(u<375)
 print('F0 verified final match',side,np.linalg.norm(base+delta-target,axis=1)[mask].mean())
print("helpers",flush=True)
V=np.load('../V52.13/Temp/filmU1.npy',mmap_mode='r');T=np.load('../V52.13/Temp/trisU1.npy',mmap_mode='r');d=dict(np.load('../V52.13/Temp/U1.npz'))
h.parts={'self':'0972/0972','L':'0938/0972','R':'0939/0972','inner':'Dress/0972','outer':'0940/0972','collar':'0937/0972','L2':'0941/0972','R2':'0942/0972','L3':'0935/0972','R3':'0936/0972'}
obs=ids(sc)
def geo(o):
 m=o.evaluated_get(C.evaluated_depsgraph_get()).data;m.calc_loop_triangles()
 x=points(m);f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return x,f
for fr in [0,171,1,13,25,37,85,120,130,140,150,160,170]+[i for i in range(171)if i not in [0,1,13,25,37,85,120,130,140,150,160,170]]:
 activate(sc,fr);cache={}
 def forid(n):
  if n not in cache:
   p,f=geo(obs[n]);p*=.001;cache[n]=(p,f,h.BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True))
  return cache[n]
 r={}
 for key,pair in h.parts.items():
  l,rr=pair.split('/');x=h.hits(*forid(l),*forid(rr),l==rr)
  if x:r[key]=x
 if r or fr in (0,1,171,170,37,100,130,150):print(fr,r,flush=True)