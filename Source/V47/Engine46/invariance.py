"""Verify material response commutes with a rigid yaw/translation of the whole animation."""
from build import *
a=read('soft')[8:31].astype(float)
Q=Rotation.from_rotvec([0,0,np.radians(73.)])
t=np.array([1.35,-.82,.1])
b=a.copy();b[:,:,4:]=a[:,:,4:]@Q.as_matrix().T+t
b[:,:,:4]=(Q*Rotation.from_quat(a[:,:,:4].reshape(-1,4))).as_quat().reshape(-1,156,4)
x=calc(a,24);y=calc(b,24)
err={'pose_mm':{},'collision_mm':{}}
for layer,label in [(1,'pose_mm'),(2,'collision_mm')]:
 for k,d in x[layer].items():
  err[label][str(k)]=float(np.linalg.norm((d@Q.as_matrix().T-y[layer][k])*1000,axis=-1).max())
err['caps_mm']=float(np.abs(x[3][:,:,:6].reshape(-1,3)@Q.as_matrix().T+t-y[3][:,:,:6].reshape(-1,3)).max()*1000)
err['peak_mm']=max(max(err[u].values()) for u in ['pose_mm','collision_mm'])
print(err['peak_mm'],err['caps_mm'])
(root/'Engine/invariance.json').write_text(json.dumps(err,indent=1))

