import os,sys,json,csv
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent; Q=P.parent; S=Q/'Scratch/Overhead'
os.environ['NUMBA_CACHE_DIR']=str(S/'cache');os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,str(Q/'Validation'))
import motion,scan,layers
import numpy as np
from geometry import skin,evaluate
from concurrent.futures import ThreadPoolExecutor
z=motion.model.load()
a=np.fromfile(P/'overhead.bin','<f4').reshape(-1,156,7)
q,meshes,ranges=scan.surfaces(Q/'Anatomy')
tree=scan.prepare(q)
cfg=list(layers.build(z,q)[0])
keep=['arm_main','upper_main','sleeve_main','cuff_main','hand_main']
groups=[layers.grp.index(k)for k in keep]
pairs=cfg[2]
arm=pairs[pairs[:,2]==layers.grp.index('body_sleeves')].reshape(6,6,7)[3:5].reshape(-1,7).copy()
arm[:,2]=cfg[-1];groups.append(cfg[-1]);cfg[-1]+=1
cfg[2]=np.vstack((pairs[np.isin(pairs[:,2],groups)],arm))
keep.append('torso_arm_sleeve')
m=scan.matrices(a)
C={int(k):v for k,v in np.load(S/'cloth.npz').items()}
B=dict(np.load(S/'body.npz'))
def one(h):
 mode,i=divmod(h,len(a))
 M=m[i]
 b=skin(q[0],q[1],q[2],M);v=skin(z['p'],z['ids'],z['w'],M)
 if mode:
  b[B['ix']]+=B['body'][i];b[ranges['shorts']]+=B['shorts'][i]
  for k,u in C.items():v[z['obj']==k]+=u[i]*.01
 x=np.vstack((v,b))
 if i in (0,9,16,21,28,37,46,56):np.save(S/f'{mode}_{i}.npy',x)
 stat=scan.intersect(b,*tree)
 geo,vis=evaluate(x,*cfg)
 rec=dict(mode='AUTO'if mode else 'LBS',frame=i+1)
 for l,j in zip('LR',[41,68]):
  rec[l+'_over_headbone']=float(1000*(a[i,j,6]-a[i,5,6]))
  rec[l+'_over_crown']=float(1000*a[i,j,6]-v[np.isin(z['obj'],[538,539]),2].max())
 for name,zv in [('self',stat[1:16,1:16]),('upper_self',stat[1:10,1:10]),('body_short',stat[1:16,16:]),('short',stat[16:,16:])]:
  rec[name+'_pairs']=int(zv[:,:,0].sum());rec[name+'_mm']=float(zv[:,:,1].sum())
 for name,j in zip(keep,groups):
  rec[name+'_pairs']=int(geo[j,0]);rec[name+'_mm']=float(geo[j,1]);rec[name+'_visible']=float(vis[j,:,0].max())
 return rec
with ThreadPoolExecutor(5)as pool:
 rows=[one(0),*pool.map(one,range(1,len(a)*2))]
with (P/'audit.csv').open('w',encoding='utf8',newline='')as fp:
 w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(rows[len(a)//2],rows[len(a)+len(a)//2],flush=True)

