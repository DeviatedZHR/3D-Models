from pathlib import Path
import os,sys,json,numpy as np
D=Path(__file__).resolve().parent
R=D.parent/'V50'
os.environ['NUMBA_CACHE_DIR']=str(D/'TempJIT')
sys.dont_write_bytecode=True
sys.path[:0]=[str(R/'Physics'),str(R/'Lining')]
from engine import skin as s,legacy_input as li
from engine.skin import sel,tris,bind,xyz,ids,w,I
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
def read(p):return json.loads(p.read_bytes())
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1,default=lambda a:a.tolist()),encoding='utf8')
seams=read(R/'Rig/seams50.json')
pairs=np.array(seams['pairs'])
owner=np.zeros(len(xyz),int)
for key,(start,n) in s.meta['objs'].items():owner[start:start+n]=int(key[-4:])
pieces=[937,938,939,940,943,946]
extra={j:dict(np.load(R/('Physics/Anatomy/'+k+'.npz'))) for j,k in [(972,'body'),(973,'shorts')]}
for j,g in enumerate(read(R/'Model/Web/garments50.json'),974):
 extra[j]={k:np.array(g[k]).reshape(-1,4 if k in ('ids','weights') else 3) for k in ['pos','ids','weights','faces']}|{'anchors':np.array(g['anchors'])}
extra[975].update(dict(np.load(R/'Lining/lining.npz')))
def edges(T):return np.unique(np.sort(np.concatenate([T[:,[j,(j+1)%3]]for j in range(3)]),1),axis=0)
def lbs(p,i,w,r,b):return ((np.einsum('ijkl,ijl->ijk',r[i],p[:,None]-bind[i])+b[i])*w[:,:,None]).sum(1)
def stream(k):return np.fromfile(R/f'Motion/Clips/{k}.bin','<f4').reshape(-1,156,7)
def index(k,f):return f-(701 if k=='legacy' else 1)
def get(k,f):return stream(k)[index(k,f)]
def at(k,f):return tuple(m[0]for m in s.matrices(get(k,f)[None]))
def length(p):return np.linalg.norm(p,axis=-1)
def unit(p):return p/np.maximum(1e-14,length(p)[...,None])
def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)
def lift(q,sg):return q*np.array([sg,1,1])
if __name__=='__main__':
 print(len(xyz),s.rig[37]);print(extra[975].keys(),np.load(R/'Lining/fit50.npz').files)
 for k in pieces:
  m=sel(k);p=xyz[m];a=np.bincount(ids[m].ravel(),weights=w[m].ravel())
  print(k,len(p),len(np.unique(p,axis=0)),np.round(p.min(0),3),np.round(p.max(0),3),{i:round(float(b),1) for i,b in enumerate(a)if b>.3})
 for k,ii in [(943,[236,240,279,346,367,386,437]),(938,[86,87,115,128,151,154]),(939,[830])]:
  for h in ii:
   a=sel(k).start+h;print(k,h,(xyz[a]*1000).round(1),ids[a],w[a].round(3))
 print([(j,b['name'] if 'name'in b else '-',list(map(float,(bind[j]*1000).round(1)))) for j,b in enumerate(s.rig)if j in [1,2,3,4,35,36,37,38,39,40,41,63,64,65,66]])
 print([(a,extra[a]['pos'].shape) for a in extra]);print(np.load(R/'Rig/ease50.npz').files)
