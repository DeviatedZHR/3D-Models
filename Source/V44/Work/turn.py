from pathlib import Path
import json,gzip,numpy as np
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[1]
dst=root/'Site/assets'
data=np.load(root/'Work/Scratch/turn.npz')
m=json.loads((dst/'full.json').read_bytes());b=gzip.decompress((dst/'full.gz').read_bytes())
M,F,K=data['M'],data['F'],data['K']
q=Rotation.from_matrix(M[:,:,:3,:3].reshape(-1,3,3)).as_quat().reshape(len(M),156,4)
anim=np.concatenate((q,(M@data['bind'])[:,:,:3,3]),2).astype('<f4')
def stream(k):return np.frombuffer(b,dtype='<f4',offset=m['segments'][k][0],count=m['segments'][k][1]//4)
a=stream('animation').reshape(576,156,7);w=stream('fitWeights').reshape(366,576)
ids=np.array([719,750,844,893,1058,1065,1192])-701
assert np.max(np.abs(w[:,ids]-K[:7].T))<.00001
assert np.max(abs(a[ids,:,4:]-anim[:7,:,4:]))<1e-5
assert np.max(abs(abs((a[ids,:,:4]*anim[:7,:,:4]).sum(2))-1))<1e-5
face={}
for key,values in zip(data['fn'],F.T):
 if not key.startswith('Game_') or np.max(np.abs(values[7:]))==0:continue
 nm=key.split('_',2)[2]
 if nm in face:assert np.max(abs(np.asarray(face[nm])-values[7:]))<1e-5
 face[nm]=values[7:].tolist()
info={'first':1277,'start':1301,'end':1397,'source':'V43 / Keystone','faceAction':face,'min':float(K[31:].min()),'max':float(K[31:].max())}
assert len(anim[7:])==121
out=anim[7:].tobytes()+K[7:].T.astype('<f4').tobytes()
(dst/'turn.gz').write_bytes(gzip.compress(out,8,mtime=0));(dst/'turn.json').write_text(json.dumps(info),'utf8')
print('Turn',len(anim[31:]),'fit range',info['min'],info['max'],'face',face.keys())

