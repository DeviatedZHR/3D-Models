"""Read the old player samples without applying any Fit or cloth corrections."""
import hashlib,json,gzip,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
asset=root.parent/'Site/assets'
def val(k):return json.loads((asset/(k+'.json')).read_bytes())
def get(k):return gzip.decompress((asset/(k+'.gz')).read_bytes())
def sha(s):return hashlib.sha256(s).hexdigest()
info=val('full');turn=val('turn')
raw=get('full');tail=get('turn')
i,n=info['segments']['animation']
a=np.frombuffer(raw,'<f4',n//4,i).reshape(-1,156,7)
b=np.frombuffer(tail,'<f4',121*156*7).reshape(-1,156,7)[24:]
assert len(a)==576 and len(b)==97 and info['start']==701 and turn['start']==1301
assert get('motion')[:165*156*7*4]==a[18:183].tobytes()
p=np.concatenate([a,b],axis=0)
assert np.isfinite(p).all()and abs(np.linalg.norm(p[:,:,:4],axis=-1)-1).max()<1.e-4
p.tofile(root/'legacy.bin')
info={'stride':156*7*4,'frames':673,'world':'XYZW + XYZ per joint, little endian float32','tracks':{'main':[701,1276,0,575],'turn':[1301,1397,576,672]},'sha256':sha(p.tobytes()),'sources_uncompressed':[sha(raw),sha(tail)]}
(root/'legacy.json').write_text(json.dumps(info,indent=1),'utf8')
print(info)

