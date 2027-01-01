"""Create a compact E3.1 handoff without runtime meshes, logs from outside the experiment, or cache copies."""
import hashlib,sys,subprocess,zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
def main():
 if not __debug__:raise RuntimeError('enable assertions')
 for args in [['replay.py','--render'],['verify.py']]:
  subprocess.run([sys.executable,'-B','-X','utf8',*args],check=True,cwd=P)
 dst=P/'PhysicsResearch-E3.1.zip';data={}
 for f in sorted(P.rglob('*')):
  if not f.is_file():continue
  rel=f.relative_to(P)
  if any(d in ('__pycache__','local','jit','cache') or d.startswith('render-profile-') for d in rel.parts):continue
  if f.suffix not in ('.py','.html','.js','.md','.csv','.log','.txt','.json','.jpg','.npz'):continue
  if f.suffix=='.npz' and rel.parts[0] not in ('ik','seeds'):continue
  assert f.resolve().is_relative_to(P)
  data['E3.1/'+rel.as_posix()]=f
 assert len([f for f in data.values()if f.suffix=='.jpg'])==2
 assert len([f for f in data.values()if f.suffix=='.npz'])==6
 hashes={}
 with zipfile.ZipFile(dst,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for k,f in data.items():
   v=f.read_bytes();hashes[k]=hashlib.sha256(v).hexdigest()
   z.writestr(k,v)
  z.writestr('SHA256SUMS.txt',''.join(h+'  '+k+'\n' for k,h in hashes.items()))
 with zipfile.ZipFile(dst)as z:
  assert z.testzip() is None and len(z.namelist())==len(hashes)+1
  for k,h in hashes.items():assert hashlib.sha256(z.read(k)).hexdigest()==h
 print('Package verified',len(data),'files + checksum manifest',dst.stat().st_size,'bytes',hashlib.sha256(dst.read_bytes()).hexdigest())
if __name__=='__main__':main()
