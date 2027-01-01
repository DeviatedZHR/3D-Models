"""Preserve exporter split normals / UV copies. No displacement is applied until after skinning."""
import json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
def prepare():
 g,m=[json.load(open(p/f'pre{n}.json',encoding='utf8'))for n in ['game','master']]
 mapping={};ret={}
 split=np.load(p.parents[1]/'V42'/'Export'/'intermediate'/'mapping.npz')
 for n in g:
  if not n.startswith('Game_09'):continue
  match=[k for k,b in m.items()if b['indices']==g[n]['indices']]
  if len(match)!=1:continue
  k=match[0]
  assert g[n]['basis']==g[n]['evaluated']==m[k]['basis']==m[k]['evaluated']
  assert abs(np.array(g[n]['matrix'])-np.eye(4)).max()<.00001 and abs(np.array(m[k]['matrix'])-np.eye(4)).max()<.00001
  cols=split[n]
  assert cols.ndim==1 and len(cols)>0 and np.min(cols)>=0 and np.max(cols)<g[n]['basis']
  mapping[n]=k
  ret[n]=cols
 (p/'names.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),'utf8')
 np.savez_compressed(p/'split.npz',**ret)
def collect(partial=False,trial=False,candidate=False):
 cache={};collar=np.load(p/'collar.npz')
 frames=collar['frames']; cache['Game_0947']=collar['Game_0947']
 if not partial:
  drape=np.load(p.parent/'Drape'/('Scratch/s3.npz' if trial else 'candidate2.npz' if candidate else 'final.npz'))
  assert np.array_equal(frames[1:],drape['frames'])
  for n in drape.files:
   if n.startswith('Game_'):
    seq=drape[n].astype('f')
    assert np.isfinite(seq).all() and len(seq)==len(frames)-1,n
    cache[n]=np.concatenate([np.zeros_like(seq[:1]),seq])
  if not trial:cache['Game_0948']=np.concatenate([np.zeros((1,225,3),'f'),np.load(p/'tie.npy')])
 return frames,cache
if __name__=='__main__':
 import sys
 if '--prepare' in sys.argv:prepare()
 frames,cache=collect('--partial' in sys.argv,'--trial' in sys.argv,'--candidate' in sys.argv)
 split=np.load(p/'split.npz')
 data={}
 for n,table in cache.items():
  cols=split[n]
  data[n]=table[:,cols].copy()
  print(n,table.shape,data[n].shape,abs(data[n]).max())
 np.savez_compressed(p/'draft.npz',frames=frames,**data)
 (p/'draft.npz').replace(p/('web_candidate.npz' if '--candidate' in sys.argv else 'web.npz'))

