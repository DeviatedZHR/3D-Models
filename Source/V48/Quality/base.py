"""Independent V48 players. No import from the Engine or Anatomy algorithms."""
import sys,os,json
from pathlib import Path
P48=Path(__file__).resolve().parent
Q=P48.parent
os.environ.setdefault("NUMBA_CACHE_DIR",str(Q/'Scratch'/'Quality'/'cache'))
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
sys.dont_write_bytecode=True
sys.path.insert(0,str(Q/'Validation'))
from layers import *
import layers, motion, scan
P=P48
OUT=Q/'SolverOutput'
def tracks48():
 out=clips()
 for tag in ('overhead','wrist','guide'):
  file=Q/'Blind'/(tag+'.bin')
  if not file.exists() and tag=='overhead':file=Q/'Overhead'/(tag+'.bin')
  if file.exists():out[tag]={'id':tag,'label':tag,'folder':file.parent,'frames':file.stat().st_size//4368,'fps':24}
 return out
def anim48(c):
 key=c['id'];path=c['folder']/(key+'.bin')
 a=np.fromfile(path,'<f4').reshape(-1,156,7)
 assert len(a)==c['frames'] and c['fps']==24 and np.isfinite(a).all() and np.abs(np.linalg.norm(a[:,:,:4],axis=2)-1).max()<.001
 return path,a
def load48(z,c,pack):
 key=c['id'];path,a=anim48(c);n=len(a)
 if key=='legacy':
  parts,tracks,info=motion.get_legacy(z);name='legacy-overlay.gz'
  overlay=pack/name
  extra,fields=decode(overlay,z['obj'],n)
  for i,values in extra.items():tracks.setdefault(i,[]).extend(values)
  info['source'][name]=sha(overlay)
  info['legacyOverlay']=fields
  return a,parts,tracks,info['source'],info
 payload={path.name:sha(path),'character.glb.gz':sha(site/'character.glb.gz')}
 values={}
 for layer in ('pose','collision'):
  file=pack/(key+'-'+layer+'.gz')
  item,_=decode(file,z['obj'],n);payload[file.name]=sha(file)
  for i,b in item.items():values.setdefault(i,[]).extend(b)
 return a,None,values,payload,None
def denominator(proj):
 target=proj[:,1].sum(0);allviews=proj.sum((0,1));rear=proj[:,-1].sum(0);front=proj[:,2].sum(0)
 return [100*e[3]/e[0] for e in (front,rear,allviews)]

