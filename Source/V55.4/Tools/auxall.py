from pathlib import Path
probe=True
exec((Path(__file__).parent/'auxloc.py').read_text('utf8'))
exec((Path(__file__).parent/'follow.py').read_text('utf8'))
follow554(s,ks,first,last,False)
import hashlib
print('move',hashlib.sha256((Path(__file__).parent/'move.py').read_bytes()).hexdigest(),flush=True)
for k in ('0939','0942'):
 o=obj(k);allids=[];aff=0
 for fr in range(first,last+1):
  a,b,t,ix=inspect(o,fr)
  if a:print(k,fr,a,b,t,flush=True);aff+=1
  allids.extend(ix.tolist())
 print('TOTAL',k,aff,'ids',sorted(set(allids)),flush=True)
