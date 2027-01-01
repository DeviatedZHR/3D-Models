"""Offline assets are authoritative for the compact release. Recreate their exact HTTP copies."""
from pathlib import Path
import hashlib,base64,json
def frames(site):
 for file in sorted((site/'offline').rglob('*.js')):
  if file.parent.name=='offline'and file.stem in ('boot','lab'):continue
  data=json.loads(file.read_text('utf8').removeprefix('Object.assign(globalThis.KFiles??={},').removesuffix(');'))
  for k,v in data.items():
   b=base64.b64decode(v,validate=True)
   yield hashlib.sha256(b).hexdigest(),b
def pairs(site):
 assets=(site/'assets').resolve()
 index=json.loads((site/'restore_http.json').read_bytes())
 for key,b in frames(site):
  for name in index.pop(key,[]):
   dest=(assets/name).resolve()
   if not dest.is_relative_to(assets):raise ValueError('Outside HTTP assets')
   yield dest,b
 if index:raise ValueError('Missing offline mirrors')
def restore(site):
 count=0
 for target,b in pairs(site):
  target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():
   if target.read_bytes()!=b:raise ValueError('Existing version differs: '+str(target))
  else:
   with target.open('xb')as out:out.write(b)
   count+=1
 print('Rebuilt',count,'HTTP assets')
 return count
if __name__=='__main__':restore(Path(__file__).resolve().parent)

