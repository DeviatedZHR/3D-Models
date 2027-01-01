from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base539 import *
import master539
def captures(sc,oo):
 rows={}
 for f in [0,37,130,150,160,163,171]:
  activate(sc,f)
  for n,(p,t) in parts(oo,C.evaluated_depsgraph_get(),['0972','Dress','0940','0939','0973']).items():
   rows[f,n]=p.copy()
 return rows
rows=captures(*begin(p9,'W2')[:2])
sc,oo,src=get()
master539.update(sc,oo,src)
test=captures(sc,oo)
diff={str(k):float(np.linalg.norm(v-test[k],axis=1).max()) for k,v in rows.items()}
print('replay',max(diff.values()),diff,flush=True)
assert max(diff.values())<.01
(A9/'replay539.json').write_text(json.dumps(dict(sha=hashlib.sha256(p9.read_bytes()).hexdigest(),max_mm=diff),indent=1))
