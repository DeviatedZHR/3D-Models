"""Append a garment-only overlay AFTER legacy V44 Fit, LBS and contact.
Input and output use canonical 0..672 order. No legacy body index is transferred."""
import build,numpy as np,json,hashlib,sys,shutil
from refit import armfit
from stocking48 import cover
from surface47 import d
q=build.root
sys.path.insert(0,str(q/'Validation'))
import motion
def solve():
 z=motion.model.load()
 blocks,contacts,manifest=motion.get_legacy(z)
 anim=np.fromfile(q/'Show/legacy.bin','<f4').reshape(673,156,7)
 R,B=build.matrices(anim)
 X={}
 for k in [938,939,959,960]:
  s=build.sel(k);idx=build.ids[s];wt=build.w[s]
  v=build.xyz[s].copy()
  h=np.broadcast_to(v,(673,len(v),3)).copy()
  for ids,vec,unit,a in blocks:
   m=(ids>=s.start)&(ids<s.stop)
   if m.any():h[:,ids[m]-s.start]+=vec[None,m]*(a[:,None,None].astype(float)*unit)
  x=np.concatenate([d.skin(h[i],idx,wt,R[i:i+1],B[i:i+1],build.bind)for i in range(len(h))])
  for row,items in contacts.items():
   for ids,delta in items:
    m=(ids>=s.start)&(ids<s.stop)
    if m.any():x[row,ids[m]-s.start]+=delta[m]*.00001
  X[k]=x
 out=armfit(anim,X);out.update(cover(anim,X))
 build.out=q/'Scratch';build.out.mkdir(exist_ok=True)
 build.packet('pose',X,out,673,'legacy')
 file=q/'SolverOutput/legacy-overlay.gz'
 shutil.copyfile(q/'Scratch/legacy-pose.gz',file)
 log={'source':manifest['source'],'size':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
  'frames':len(anim),'max_mm':{k:float(1000*build.length(v).max())for k,v in out.items()}}
 print(log)
 (q/'Engine/legacy-overlay.json').write_text(json.dumps(log,indent=1),'utf8')
if __name__=='__main__':solve()

