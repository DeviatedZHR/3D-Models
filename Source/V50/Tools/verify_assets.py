"""Cross-check canonical bones, full and interactive packed streams, Blender and browser results."""
import json,gzip,numpy as np,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def read(name):return json.loads((R/name).read_bytes())
def h(raw):return hashlib.sha256(raw).hexdigest()
c=read('Motion/catalog.json');rig=read('Rig/rig156.json')
assert len(rig)==156 and c['rig_sha256']==h((R/'Rig/rig156.json').read_bytes())
glb=gzip.decompress((R/'Model/Web/character-static.glb.gz').read_bytes())
assert h(glb)==read('Model/Web/static-full.json')['assetHash']==read('Model/Web/static-model.json')['assetHash']==read('Rig/cloth50.json')['GLB']
routes=read('Runtime/routes.json')
def asset(name):return gzip.decompress((R/routes[name]).read_bytes())
n=0
for row in c['clips']:
 b=(R/row['path']).read_bytes();a=np.frombuffer(b,'<f4').reshape(row['frames'],156,7)
 assert h(b)==row['sha256'] and np.isfinite(a).all() and np.max(abs(np.linalg.norm(a[:,:,:4],axis=2)-1))<.0001
 if row['id']=='legacy':
  S=156*7*4
  assert b==asset('full.gz')[:576*S]+asset('turn.gz')[24*S:121*S]
  assert b[18*S:183*S]==asset('motion.gz')[:165*S]
 else:assert b==asset(row['group']+'/'+row['id']+'.gz')
 n+=len(a)
assert n==2611
for k in ['master','game']:
 r=read('Validation/V50/'+k+'-finished.json')
 assert r['frames']==n and r['pass_seams'] and r['reopened']
 assert r['model']==h((R/'Model/Blender'/(k+'.blend')).read_bytes())
A,B=[np.load(R/('Validation/V50/'+role+'-finished.npz')) for role in ['master','game']]
assert len(A.files)==81 and A.files==B.files
print('Blender 9 frames x 9 objects, max xyz mm:',max(abs(A[k]-B[k]).max() for k in A.files)*1000)
b=read('Review/browser.json')
assert b['checked']==2611 and not b['disagreements'] and b['union']['max_mm'][2]<1 and b['union']['max_mm'][3]<1
assert read('Validation/Physics/recompute.json')['verified']
print('V50 OK / 2611 samples / 156 joints / split historical and independent tracks')

