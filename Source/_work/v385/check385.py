"""Verify all source hashes and batch-reproduced transforms in a non-destructive scratch directory."""
from library385 import *
import contextlib,io,tempfile,hashlib
def run():
 checks={}
 with tempfile.TemporaryDirectory(prefix='verify_',dir=ROOT) as d:
  out=Path(d)
  with contextlib.redirect_stdout(io.StringIO()):batch(out=out)
  for name in jobs:
   a=dict(np.load(ROOT/'clips'/(name+'.npz')))
   b=dict(np.load(out/(name+'.npz')))
   assert np.array_equal(a['names'],b['names'])
   diff={k:float(np.max(np.abs(a[k]-b[k])))for k in a if k!='names'}
   source=json.loads((ROOT/'clips'/(name+'.json')).read_text('utf8'))
   checks[name]=dict(hash_ok=hashlib.sha256(next((ROOT/'data').rglob(source['bvh'])).read_bytes()).hexdigest()==source['sha256'],max_abs=diff,samples=len(a['Cpos']))
   print(name,max(diff.values()),flush=True)
 (ROOT/'retarget_rebuild.json').write_text(json.dumps(checks,indent=1),'utf8')
if __name__=='__main__':run()

