"""One path for all independent tracks. Optional prop height is scene metadata."""
import build,sys,json,numpy as np,os,time
from surface47 import d
Q=build.root
build.out=Q/'SolverOutput';build.out.mkdir(exist_ok=True)
def run(ids):
 for id in ids:
  a=np.fromfile(d.take(id),'<f4').reshape(-1,156,7)
  build.read=lambda k:a
  tr={}if '--trace'in sys.argv else None
  if '--body'in sys.argv:d.run(id)
  meta=json.loads((Q/'Engine/props.json').read_bytes())
  build.bake(dict(id=id,fps=24,frames=len(a),trace=tr,plane=meta.get(id)))
  if tr is not None:np.savez(Q/'Scratch'/('joint_'+id+'.npz'),**tr)
if __name__=='__main__':run([k for k in sys.argv[1:]if not k.startswith('--')])
