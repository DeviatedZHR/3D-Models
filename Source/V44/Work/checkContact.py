import json, numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent.parent
m=json.loads((p/'Site/assets/model.json').read_bytes())
data=np.load(p/'Bind/web.npz')
a=np.fromfile(p/'Work/Scratch/decoded.bin',dtype='f4').reshape(673,20000,3)
out={}
for k in data.files[1:]:
 i,n=m['objs'][k];j=i-84000
 d=np.linalg.norm(data[k][1:]-a[:,j:j+n],axis=2)*1000
 assert d.max()<.009
 out[k]=[float(d.max()),float(d.mean())]
 a[:,j:j+n]=0
assert not a.any()
(p/'Review/ContactError.json').write_text(json.dumps(out))
print('max mm',max(x[0]for x in out.values()))