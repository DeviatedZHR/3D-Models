"""Local metadata and FK check. Only opens original BVH and text inside this directory."""
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
import re, json, hashlib
p=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def arr(a):return np.round(np.asarray(a),6).tolist()
sources={
 'bandai':dict(author='Bandai Namco Research Inc.',repo='https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset',license='CC BY-NC 4.0',notice='https://creativecommons.org/licenses/by-nc/4.0/',scale_m=.01,basis='Estimated from the translated dimensions of the adult skeleton, positions in cm',up='Y',fps=30),
 'cmu':dict(author='Carnegie Mellon University Graphics Lab, NSF EIA-0196217. MotionBuilder-friendly BVH conversion by Bruce Hahne, 2010. GitHub mirror by una-dinosauria.',repo='https://github.com/una-dinosauria/cmu-mocap',license='CMU research use, no resale of data even after conversion. See READMEFIRST.txt.',notice='https://mocap.cs.cmu.edu/',scale_m=.0254/.45,basis='Provisional scale consistent with CMU source ASF convention and Hips height, not a BVH header field. https://mocap.cs.cmu.edu/info.php',up='Y',fps=120),
 'hold':dict(author='RAI Institute in collaboration with Boston Dynamics',repo='https://github.com/rai-opensource/hold',license='CC BY 4.0',notice='https://creativecommons.org/licenses/by/4.0/',scale_m=1,basis='Estimated from Hips, sole and offset lengths, 100% scale in metres',up='Z',fps=120)
}
def load(f):
 txt=f.read_text(encoding='ascii')
 assert txt.strip().startswith('HIERARCHY') and 'oid sha256:' not in txt
 hier,motion=txt.split('MOTION')
 joints={}; stack=[];name=None;offset=0
 for line in hier.splitlines():
  a=line.split()
  if not a:continue
  if a[0] in ('ROOT','JOINT','End'):
   name=a[1] if a[0]!='End' else stack[-1]+'_end'
   if a[0]=="End" and name in joints: name+="_2"
   assert name not in joints
   joints[name]={'parent':stack[-1] if stack else None,'start':offset,'channels':[]}
  elif a[0]=='{':stack.append(name)
  elif a[0]=='}':stack.pop()
  elif a[0]=='OFFSET': joints[stack[-1]]['offset']=[float(n) for n in a[1:4]]
  elif a[0]=='CHANNELS':
   assert len(a)-2==int(a[1])
   joints[stack[-1]]['channels']=a[2:];offset+=len(a)-2
 assert not stack
 lines=motion.strip().splitlines()
 n=int(lines[0].split(':')[1]);step=float(lines[1].split(':')[1])
 assert len(lines[2:])==n
 mat=np.array([s.split() for s in lines[2:]],float)
 assert mat.shape==(n,offset) and np.isfinite(mat).all()
 return joints,mat,step
def fk(js,mat,scale):
 world={};rot={}
 for k,v in js.items():
  c=v['channels'];i=v['start']
  if not c:continue
  p=v['parent']
  chan=mat[:,i:i+len(c)]
  if len(c)==6:
   assert c[:3]==['Xposition','Yposition','Zposition']
   loc=chan[:,:3]*scale
  else:loc=np.broadcast_to(np.array(v['offset'])*scale,(len(mat),3))
  base=Rotation.from_euler(''.join(s[0]for s in c[-3:]),chan[:,-3:],degrees=True)
  world[k]=world[p]+rot[p].apply(loc) if p else loc
  rot[k]=rot[p]*base if p else base
 return world
def check(f):
 typ=f.parent.name; source=sources[typ]; scale=source['scale_m']
 if typ=='bandai': rel='master/dataset/Bandai-Namco-Research-Motiondataset-'+f.name[8]+'/data/'+f.name
 elif typ=='cmu':rel='master/data/014/'+f.name
 else:rel='main/data/bvh/100_percent_scale/'+f.name
 j,x,dt=load(f)
 hz=source['fps']
 assert abs(1/dt-hz)<0.01
 world=fk(j,x,scale)
 start=int(typ=='cmu')
 idx='XYZ'.index(source['up'])
 lateral=[i for i in range(3) if i!=idx]
 hip=world['Hips'][start:]
 head=world['Head'][start:]
 l,r=('UpperLeg_L','UpperLeg_R') if typ=='bandai' else ('LeftUpLeg','RightUpLeg')
 v=world[l][start:]-world[r][start:]
 yaw=np.unwrap(np.arctan2(v[:,lateral[1]],v[:,lateral[0]]))*180/np.pi
 bodyang=np.arccos(np.clip((head[:,idx]-hip[:,idx])/np.linalg.norm(head-hip,axis=1),-1,1))*180/np.pi
 lh,rh=('Hand_L','Hand_R') if typ=='bandai' else ('LeftHand','RightHand')
 lft,rft=('Foot_L','Foot_R') if typ=='bandai' else ('LeftFoot','RightFoot')
 limits=dict(hip_height_m=arr([hip[:,idx].min(),hip[:,idx].max()]),hip_delta_xyz_m=arr(hip[-1]-hip[0]),lowest_foot_joint_m=arr([world[n][start:,idx].min() for n in (lft,rft)]),peak_hand_height_m=arr([world[n][start:,idx].max()for n in (lh,rh)]),peak_lean_from_hips_to_head_deg=arr(bodyang.max()),peak_lean_frame=int(np.argmax(bodyang))+start,hip_axis_change_range_degrees=arr([yaw.min()-yaw[0],yaw.max()-yaw[0]]))
 if typ=='hold':
  print(f.name,'yaw delta each half s',np.round(yaw[:1800:60]-yaw[0],1))
  print('minimum heels',[np.min(world[n][:,idx]) for n in ('LeftSoleHeel_Estimated','RightSoleHeel_Estimated')])
 print(f.name,'Hips height',limits['hip_height_m'],'hand peaks',limits['peak_hand_height_m'],'max lean',limits['peak_lean_from_hips_to_head_deg'],limits['peak_lean_frame'])
 return dict(path=f.relative_to(p).as_posix(),source=typ,github=source['repo']+'/blob/'+rel,bytes=f.stat().st_size,sha256=sha(f),original_frame_count=len(x),dt_as_written_s=dt,fps_nominal=hz,first_motion_frame_zero_based=start,span_motion_seconds_nominal=(len(x)-1-start)/hz,first_frame_T_pose=(typ=='cmu'),root=next(iter(j)),total_channels=x.shape[1],joint_count=len(world),translation_channel_nodes=[k for k,v in j.items() if len(v['channels'])==6],rotation_orders=sorted(set(''.join(z[0]for z in v['channels'][-3:])for v in j.values() if v['channels'])),world_origin_range_xyz_m=arr(np.ptp(world[next(iter(j))],axis=0)),fk=limits,hierarchy=j)
if __name__=='__main__':
 files=[check(f) for f in sorted(p.glob('*/*.bvh'))]
 notices={f.relative_to(p).as_posix():sha(f) for f in p.glob('*/*.txt')}
 (p/'sources.json').write_text(json.dumps(dict(sources=sources,files=files,licenses_sha256=notices),ensure_ascii=False,indent=2),encoding='utf8')
 print('Passed',len(files),'files',sum(a['original_frame_count']for a in files),'rows')
