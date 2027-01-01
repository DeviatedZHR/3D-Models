"""Rehydrate mirrored binary tracks in the compact standalone website. Python 3.10+."""
from pathlib import Path
import base64,json
def pairs(site):
 for d in ['lab','cross','moves','v46']:
  for f in sorted((site/'offline'/d).glob('*.gz.js')):
   data=json.loads(f.read_text('utf8').removeprefix('Object.assign(globalThis.KFiles??={},').removesuffix(');'))
   assert len(data)==1
   key,blob=next(iter(data.items()))
   name=f.name[:-3]
   assert key in (name,d+'/'+name)
   yield site/'assets'/d/name,base64.b64decode(blob,validate=True)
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
if __name__=='__main__':restore(Path(__file__).resolve().parent)
