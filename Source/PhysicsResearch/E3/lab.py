"""E3. Frozen V49 in, private small window output. Commands are single-threaded."""
import os,sys,json,hashlib,csv,time,platform,importlib.util
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parent.parent
V=ROOT/'V49'
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS']:os.environ[key]='1'
sys.dont_write_bytecode=True
os.environ['NUMBA_CACHE_DIR']=str(P/'jit')
sys.path[:0]=[str(V/'Physics'),str(ROOT/'V48/QA')]
import numpy as np,scipy,numba
from engine import skin as gl
from engine import drive
import geometry as geo
assert Path(geo.refit._cache.cache_path).is_relative_to(P)
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d
from numpy.linalg import norm
from functools import lru_cache
# Phase labels describe input windows, not keyframes or IK targets.
windows={'seat':[(15,23,'avoid'),(60,68,'support'),(113,121,'slide')],
         'wrist':[(15,23,'avoid'),(60,68,'support'),(113,121,'slide')],'rise':[(9,17,'avoid')]}
margin=3
def span(a,b):return np.arange(a-margin,b+margin+1)
def sha(f):
 with open(f,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def log(path,d):
 with path.open('x',encoding='utf8') as f:json.dump(d,f,indent=1,ensure_ascii=False,allow_nan=False,default=lambda x:x.item())
def table(file,rows):
 with file.open('x',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def refs():
 arch=V/'Baseline.sha256';pins=ROOT/'工程管理/interfaces.json'
 assert sha(arch)==json.loads(pins.read_bytes())['base_manifest']
 ref={line[66:]:line[:64] for line in arch.read_text('utf-8-sig').splitlines() if line}
 deps=[V/'Physics/props.json',V/'Physics/solve.py',V/'Model/Web/static-full.json',V/'Model/Web/character-static.glb.gz',V/'Rig/rig156.json',V/'Motion/catalog.json',V/'Rig/rig.json',V/'Rig/shoe.npz',V/'Motion/retarget.py',V/'Motion/bvh385.py']
 for c in windows:
  deps.extend([V/f'Motion/Clips/{c}.bin',V/f'Cache/Anatomy/Delta/{c}.npz',*[V/f'Cache/SolverOutput/{c}-{y}.gz' for y in ('pose','collision')]])
 for c in ['seat','rise']:
  f=V/f'Motion/Controls/{c}.json'
  deps.extend([f,V/'Motion/sources'/json.loads(f.read_bytes())['source']])
 deps.extend((V/'Physics/engine').glob('*.py'));deps.extend((V/'Physics/Anatomy').glob('*.npz'))
 out={}
 for x in deps:
  k=x.relative_to(V).as_posix();h=sha(x)
  if h!=ref.get(k):raise RuntimeError('frozen input changed: '+k)
  out['V49/'+k]=h
 for x in [arch,pins,ROOT/'V48/QA/geometry.py',ROOT/'V48/Blind/hands.csv',ROOT/'V48/Validation/palms.py',P.parent/'surface.py']:
  out[x.relative_to(ROOT).as_posix()]=sha(x)
 return out
@lru_cache(None)
def motion(clip):
 return np.fromfile(V/f'Motion/Clips/{clip}.bin','<f4').reshape(-1,156,7)
def unit(v):return v/np.maximum(norm(v,axis=-1,keepdims=True),1e-12)
def dot(a,b):return (a*b).sum(-1)
def toq(m):return Rot.from_matrix(m.reshape(-1,3,3)).as_quat().reshape(m.shape[:-2]+(4,))
def exp(u):return Rot.from_rotvec(u.reshape(-1,3)).as_matrix().reshape(u.shape[:-1]+(3,3))
def logR(u):return Rot.from_matrix(u.reshape(-1,3,3)).as_rotvec().reshape(u.shape[:-2]+(3,))
def mv(m,x):return np.einsum('...ij,...j->...i',m,x)
if __name__=='__main__':
 d=refs()
 print(len(d),'frozen inputs')
 print({k:bool(importlib.util.find_spec(k)) for k in ['pymomentum','mink','mujoco','qpsolvers']})
 print([len(motion(c))for c in windows])
 print('JIT',geo.refit._cache.cache_path)
