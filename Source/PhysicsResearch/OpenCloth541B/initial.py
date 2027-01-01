from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify as m
import numpy as np
keys='0938 0939 0941 0942 0937 0943 0954 0958 0000 in out body facing 0948 0949 0950 0952 side mid turn flap rim'.split()
data={k:m.read(k) for k in keys};pairs={}
for i in range(172):
 v={k:x['p'][i] for k,x in data.items()};f={k:m.frame(x['f'],i) for k,x in data.items()}
 t={k:m.tree(v[k],f[k]) for k in keys}
 for k in '0938 0939 0948 0949 0950'.split():
  for z in keys:
   h=len(t[k].overlap(t[z])) if k!=z else m.selfhit(t[k],f[k])
   if h:pairs.setdefault(k+'_'+z,[]).append([i,h])
for k,h in pairs.items():print(k,len(h),max(p[1]for p in h))
import json
(m.out/'initial.json').write_text(json.dumps(pairs))