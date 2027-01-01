"""Re-target measured W2 to PMX with the V52.11 archived FK+leg two-bone IK solver.
Body FK from sampled matrices. For legs only use animated hips and target ankles.
These are synthetic comparisons, not original game motion.
"""
import os,sys
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parents[1];P=R.parent;U=R/'Temp'
sys.path.insert(0,str(P/'V52.11/Tools'))
import refs11 as rr
motion=dict(np.load(U/'poseAction.npz'))
frames=motion['f'].copy()
motion['f'][131:171]=150 # solver sentinel only, activates two-bone branch on lower-body poses
names=['DEF-'+n for n in ['Spine','RibCage','Chest','Neck','Head']+[n+'.'+s for s in 'RL' for n in ['Shoulder','UpperArm_1','Forearm_1','Wrist','Finger_Middle1','Thigh_1','Knee_1','Foot','Toes']]]
source=['上半身','上半身1','上半身2','首','頭']+[s+p for s in '右左' for p in ['肩','腕','ひじ','手首','中指１','足','ひざ','足首','つま先']]
target=motion['h'][:,[motion['bn'].tolist().index(n)for n in names]]
report=dict(kind='Project retargeted test, NOT Endfield engine motion. Inputs poseAction.npz, references original project PMX. Lower body matched by pelvis and relative ankle targets; prior refs are independent key poses.',frames=frames.tolist(),units='mm',names=names,errors={})
for key in 'DX':
 d=dict(np.load(P/f'V53.3/Temp/refs{key}.npz'))
 m=dict(np.load(rr.F/(key+'.npz')));m['n']=m['n'].tolist()
 assert np.array_equal(m['part'],d['part'])
 vi=[];ji=[];e=[]
 for j,f in enumerate(frames):
  v,q,err=rr.retarget(m,motion,j);vi.append(v.astype('f'));ji.append(q[[m['n'].index(n)for n in source]]);e.append(err)
 J=np.array(ji)
 offset=np.linalg.norm(J-target,axis=2)
 row=dict(ankle_ik_error_mm=e,hip_knee_ankle_max_offset_mm=np.max(offset[1:,[10,11,12,19,20,21]],axis=1).tolist(),all_offset_mm=offset.tolist(),match_at_archived_poses={})
 for f in [150,160]:
  i=frames.tolist().index(f);j=d['frames'].tolist().index(f)
  delta=np.linalg.norm(J[i]-d['joints'][j],axis=1)
  row['match_at_archived_poses'][f]=dict(leg_mm=float(np.max(delta[[10,11,12,19,20,21]])),all_max_mm=float(np.max(delta)),max_vertex_mm=float(np.linalg.norm(vi[i]-d['v'][j],axis=1).max()))
 report['errors'][key]=row
 d.update(v=np.array(vi),joints=J.astype('f'),frames=frames)
 np.savez(U/('pose'+key+'.npz'),**d)
 print(key,'leg max',np.max(row['hip_knee_ankle_max_offset_mm']),'IK',max(e),'archived key delta',row['match_at_archived_poses'],flush=True)
(R/'Audit/poseReference.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')