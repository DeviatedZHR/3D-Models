"""Shared single-process V49 read-only context. All numerical units in IK are mm."""
from pathlib import Path
import os,sys,json,csv,time,hashlib,io,gzip
P=Path(__file__).resolve().parent
ROOT=P.parents[1];V=ROOT/'V49';OLD=P.parent/'E3'
if not __debug__:raise ValueError('need assertions')
sys.dont_write_bytecode=True
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
os.environ['NUMBA_CACHE_DIR']=str(P/'jit')
sys.path[:0]=[str(V/'Physics'),str(ROOT/'V48/QA')]
import numpy as np
from numpy.linalg import norm
from engine import drive,build,skin as gl
assert Path(build.normal._cache.cache_path).is_relative_to(P)
lengths={'seat':125,'rise':181}
def motion(c):
 a=np.fromfile(V/'Motion/Clips'/(c+'.bin'),'<f4').reshape(lengths[c],156,7)
 a.setflags(write=False)
 return a
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(path,data):
 path.parent.mkdir(exist_ok=True,parents=True)
 with path.open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False,indent=1,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist(),allow_nan=False)
def csvout(path,rows):
 path.parent.mkdir(exist_ok=True,parents=True)
 with path.open('x',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def refs(c):
 a=V/'Baseline.sha256'
 files=[V/x for x in ['Physics/solve.py','Physics/props.json','Model/Web/static-full.json','Model/Web/character-static.glb.gz','Rig/rig156.json','Rig/rig.json','Rig/shoe.npz','Motion/catalog.json','Motion/retarget.py','Motion/bvh385.py','Physics/reference.json',f'Motion/Clips/{c}.bin',f'Cache/Anatomy/Delta/{c}.npz',f'Motion/Controls/{c}.json']]
 files+=list((V/'Physics/engine').glob('*.py'))+list((V/'Physics/Anatomy').glob('*.npz'))
 files+=[V/'Cache/SolverOutput'/f'{c}-{k}.gz'for k in ['pose','collision','caps']]
 files+=[V/'Motion/sources'/json.loads(files[13].read_bytes())['source']]
 arch={i[66:]:i[:64]for i in a.read_text('utf-8-sig').splitlines()if i}
 assert sha(a)==json.loads((ROOT/'工程管理/interfaces.json').read_bytes())['base_manifest']
 r={str(f.relative_to(ROOT).as_posix()):sha(f)for f in files+[a,ROOT/'V48/QA/geometry.py',P.parent/'surface.py']}
 for k,h in r.items():
  if k.startswith('V49/') and k!='V49/Baseline.sha256':assert arch[k[4:]]==h,k
 return r
def sparse(body,p,q):
 a={}
 for k in ['body','shorts']:
  a[k+'_idx']=body[k+'_idx'];a[k]=np.rint(body[k]*1e5).astype('<i2')
 idx=[];dx=[]
 for k in p:
  v=np.rint(p[k]*1e5).astype('i4')+np.rint(q[k]*1e5).astype('i4')
  assert abs(v).max()<32767
  s=np.flatnonzero(v.any((0,2)));idx.append(gl.sel(k).start+s);dx.append(v[:,s].astype('<i2'))
 a['idx']=np.concatenate(idx);a['dx']=np.concatenate(dx,axis=1)
 return a
def savez(f,**z):
 f.parent.mkdir(exist_ok=True,parents=True)
 with f.open('xb') as fo:np.savez_compressed(fo,**z)

