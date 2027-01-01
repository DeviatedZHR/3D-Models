from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path[:0]=[str(Path('Tools').resolve()),str(Path('../V53.2/Tools').resolve())]
from core532 import *
import torso533,hits532 as hit,stretch532
rr.load(P)
sc=next(s for s in B.scenes if s.get('trial')=='R1')
activate(sc,0)
ob=ids(sc);o=ob['0972']
d=dict(np.load(U/'R1.npz'));v=np.load(U/'filmR1.npy',mmap_mode='r');f=np.load(U/'trisR1.npy',mmap_mode='r')
mask=d['ids'][d['part']]=='0972'
print('mesh',o.name,len(o.data.vertices),o.matrix_world,flush=True)
print('apply',torso533.apply(sc,ob),flush=True)
hit.parts={k:p for k,p in hit.parts.items() if '0972' in p}
units=ob;size=mask.sum();ids=np.where(mask)[0]
rows={};dx=[]
for j in [0,1,37,130,140,150,160,171]+[t for t in range(2,171) if t not in [37,130,140,150,160]]:
 activate(sc,j);dg=C.evaluated_depsgraph_get();obx=o.evaluated_get(dg);m=obx.data;mat=np.asarray(obx.matrix_world)
 p=v[j].copy() if j<171 else np.load(U/'naturalR1.npz')['v'][0]
 new=morph10.coords(m.vertices)@mat[:3,:3].T+mat[:3,3]*1000
 dx.append([j,float(abs(new-p[mask]).max())])
 p[mask]=new
 tris=f[j].copy() if j<171 else d['f'].copy()
 m.calc_loop_triangles();nt=len(m.loop_triangles);idx=np.empty((nt,3),'i');m.loop_triangles.foreach_get('vertices',idx.ravel())
 tris[mask[tris[:,0]]]=idx+ids[0]
 hits={t:n for t,n in hit.sample(p,hit.faces(d,tris)).items() if n}
 if hits:rows[j]=hits
 if j in [0,1,37,130,140,150,160,171] or hits:print(j,dx[-1],hits,flush=True)
print('complete',max(x[1]for x in dx),len(dx),rows,flush=True)

