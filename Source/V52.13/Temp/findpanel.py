import sys,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'))
import hits13 as h
h.parts={'s':'0939/0974'};d=dict(np.load('Temp/U1.npz'));v=np.load('Temp/filmU1.npy',mmap_mode='r');f=np.load('Temp/trisU1.npy',mmap_mode='r')
s=json.loads(Path('Audit/seams11.json').read_bytes());seams={n:set(i[t.index(n)]for k,l in s.items()for t in [k.split('_')] if n in t for i in l)for n in ['0939','0974']}
def located(i):
 g=h.faces(d,f[i])
 def item(k):
  sl,a,tl=g[k];p=v[i,sl].astype('d')*.001
  return p,a,h.BVHTree.FromPolygons(p.tolist(),tl,all_triangles=True)
 p,a,x=item('0939');q,b,y=item('0974')
 r=[]
 for j,k in x.overlap(y):
  z=np.linalg.norm(p[a[j],None,:]-q[b[k],:][None,:,:],axis=2)
  if z.min()<=.000002:continue
  r.append((tuple(a[j].tolist()),tuple(b[k].tolist())))
 return r
Z={}
for i in range(171):
 for pair in located(i):
  Z[pair]=Z.get(pair,[])+[i]
print(len(Z))
for (a,b),fl in list(Z.items())[:20]:
 print(a,b,'free',set(a)-seams['0939'],set(b)-seams['0974'],min(fl),max(fl),len(fl))
print(seams['0974'])
g=h.faces(d,f[1])
for k,j in [('0939',0),('0974',1)]:
 for t in set(n for a in Z for n in a[j]):print(k,t,v[1,g[k][0]][t].round(1))

