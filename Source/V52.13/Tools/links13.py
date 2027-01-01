"""Attachments and non-structural pieces. Also certify the extra display pose independently."""
import sys,numpy as np,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import hits13 as h
A=h.A; T=h.T
extra={'panelL':'0938/0974','panelR':'0939/0974','stitchL':'0938/0943','stitchR':'0939/0943','edgingL':'0941/0955','edgingR':'0942/0956','stitchSelf':'0943/0943','sleevePin':'0939/0954','clipL':'0937/0938','clipR':'0937/0939'}
base=h.parts.copy(); a=json.loads((A/'contacts.json').read_bytes())
out=dict(source=a['sha256'],pairs=extra,models={},summary={})
def seam(v,d):
 labs=d['ids'][d['part']];results={}
 for key,pairs in json.loads((A/'seams11.json').read_bytes()).items():
  i,j=key.split('_');x,y=np.asarray(pairs).T
  results[key]=float(np.linalg.norm(v[labs==i][x]-v[labs==j][y],axis=1).max())
 return results
for k in ('U1','T1'):
 h.parts=extra
 d=dict(np.load(T/f'{k}.npz'));v=np.load(T/('film'+k+'.npy'),mmap_mode='r');f=np.load(T/('tris'+k+'.npy'),mmap_mode='r')
 series=[h.sample(v[t],h.faces(d,f[t])) for t in range(171)]
 for t in a['frames']:
  for tag,n in extra.items():assert series[t][tag]==a['scenes'][k][str(t)]['hits'].get(n,0),(k,t,tag)
 out['models'][k]={tag:[p[tag]for p in series[1:]]for tag in extra}
 out['summary'][k]={tag:dict(nonzero=sum(x>0 for x in s),max=max(s),peakFrame=(s.index(max(s))+1 if max(s) else None))for tag,s in out['models'][k].items()}
 if k=='U1':
  p=np.load(T/'natural.npz')['v']
  out['extra_pose']=dict(seams_max_mm=seam(p,d),contacts=a['natural']['hits'])
  assert max(out['extra_pose']['seams_max_mm'].values())<.01
 print(k,out['summary'][k],flush=True)
(A/'links13.json').write_text(json.dumps(out,separators=(',',':')),'utf8')

