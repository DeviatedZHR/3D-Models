"""Rebuild the compact guide capture with the project's V58 calibrated BVH retargeter.
Source © 2022 Bandai Namco Research Inc., CC BY-NC 4.0. Full take, mirrored.
"""
from pathlib import Path
import sys,json,hashlib
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rot,Slerp
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'V58/Tools'))
from arms58 import transfer,basis,xyz,blur
src=here/'moveguide.bvh'
channels,info=transfer(src)
n=info['frames'];assert n==69
names=['肩','腕','腕捩','ひじ','手捩','手首']
mirror=np.diag([-1.,1.,1.])
def mat(name):
 R=Rot.from_quat(channels[name][:,[1,2,3,0]]).as_matrix()
 return mirror@basis(name)@R@basis(name).T@mirror
frames=np.arange(149)
t=PchipInterpolator([0,21,38,58,92,111,130,148],[0,12,20,26,39,48,58,68])(frames)
def encode(R):
 # Short, rounded accelerations in local angular space. No per-pose corrections.
 v=Rot.from_matrix(R).as_rotvec()
 R0=Rot.from_rotvec(blur(v,.89));q=Slerp(np.arange(len(R)),R0)(t).as_quat()[:,[3,0,1,2]]
 q[1:]*=np.cumprod(np.where(np.sum(q[1:]*q[:-1],1)<0,-1.,1.))[:,None]
 return q.astype('f')
out={'u':t}
for src_side,target_side in [('右','左'),('左','右')]:
 for key in names:
  b=basis(target_side+key)
  out[target_side+key]=encode(b.T@mat(src_side+key)@b)
# Capture breathing, tilt and shoulder timing, separate from the directed attention.
for name in ('上半身1','上半身2','首','頭'):out[name]=encode(mat(name))
np.savez_compressed(here/'moveguide.npz',**out)
meta={'file':'dataset-1_guide_normal_001.bvh','local':'Tools/moveguide.bvh','license':'CC BY-NC 4.0','credit':'© 2022 Bandai Namco Research Inc. All Rights Reserved.','url':'https://raw.githubusercontent.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/master/dataset/Bandai-Namco-Research-Motiondataset-1/data/dataset-1_guide_normal_001.bvh','sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'frames':info['source_count'],'hz':info['source_rate_hz'],'retarget':'V58/Tools/arms58.py. Mirrored, time-warped, smoothed, oriented to the guide target. Finger curl and spread are procedural.','bridge':hashlib.sha256((here/'moveguide.npz').read_bytes()).hexdigest()}
(here.parent/'Audit/moveguide.json').write_text(json.dumps(meta,indent=1,ensure_ascii=False),'utf8')
print(meta)
