from pathlib import Path
import json,numpy as np
from scipy.spatial.transform import Rotation
p=Path(__file__).resolve().parent
A=np.load(p/'motion.npz');N=A['names'];M=A['A'].astype(float)
assert M.shape[0]==385
assert np.array_equal(M[0],M[-1])
summary={'evaluation':'source skeleton RIG_FEMEND, 385 samples using V36 Action module, no garment metrics','max_initial_return_matrix_diff':float(np.max(np.abs(M[0]-M[-1]))),'curves':{}}
for i,n in enumerate(N):
 ori=Rotation.from_matrix(M[:,i,:3,:3]); rot=np.degrees((ori[1:]*ori[:-1].inv()).magnitude()); disp=np.linalg.norm(np.diff(M[:,i,:3,3]*1000,axis=0),axis=1)
 summary['curves'][str(n)]=dict(peak_deg_frame=round(rot.max(),4),frame_peak_rotation=int(rot.argmax()+2),peak_mm_frame=round(disp.max(),3),frame_peak_translation=int(disp.argmax()+2),test_thumb_delta_deg=round(float(np.degrees((ori[160].inv()*ori[168]).magnitude())),4))
for i,suf in [(0,'.L'),(7,'.R')]:
 q=M[:,i:i+3,:3,3]
 a=np.diff(q,axis=1)
 angle=lambda a,b:np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',a,b)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1),-1,1)))
 ang=angle(a[:,0],a[:,1]);summary['elbow_deg'+suf]=[round(x,3) for x in ang]
 print(suf,'elbow',ang[[0,24,54,84,108,122]],'max',ang.max())
print('thumb',summary['curves']['Finger_Thumb1.L']['test_thumb_delta_deg'])
print('peak',max((item['peak_deg_frame'],n)for n,item in summary['curves'].items()if 'Finger'not in n))
(p/'trajectory.json').write_text(json.dumps(summary,indent=1),'utf8')

