"""Reproduce the protected V50 peak-frame projection using original 156-joint stream."""
from pathlib import Path
import math, json, numpy as np
B=Path(__file__).resolve().parent
R=B.parents[1]/'V50'
TABLE={x['id']:x for x in json.loads((R/'Motion/catalog.json').read_bytes())['clips']}
SHOTS={
'guide-007':(180,0,.695),'guide-037':(180,0,.695),'guide-038':(-155,0,.695),
'left-063':(-90,0,.695),'overhead-026':(-90,0,.695),'young-010':(20,0,.81),
'seat-107':(35,20,1.05),'seat-117':(0,50,1.00),'bend-077':(50,22,.95),
'legacy-749':(90,0,.695),'happy-047':(0,0,.81),'happy-052':(-30,2,.83),
'seat-064':(0,0,1.1),'soft-050':(30,0,.81),'guide-039':(-155,0,.695)}
DEFAULT=tuple(SHOTS)
for label,indices,shot in [('young',range(7,14),'young-010'),('overhead',range(25,28),'overhead-026'),('legacy',[748,750,781],'legacy-749'),('left',range(62,67),'left-063'),('seat',[106,108],'seat-107')]:
 for f in indices: SHOTS.setdefault(f'{label}-{f:03d}',SHOTS[shot])
def pose(key):
 name,f=key.split('-')
 t=TABLE[name];i=int(f)-(701 if name=='legacy' else 1)
 if not 0<=i<t['frames']: raise ValueError(key)
 return np.fromfile(R/t['path'],offset=i*156*28,count=156*7,dtype='<f4').reshape(156,7)
def camera(key,angles=None):
 W,H=860,790
 anim=pose(key);u,v,w=map(float,anim[0,4:7]);p,q,z=map(float,anim[3,4:7])
 yaw,pitch,span=angles or SHOTS[key];a,b=map(math.radians,[yaw,pitch])
 ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
 x,y=p+.017-u,q-v
 d=1-.18*(sa*x-ca*y)*cb
 sx=-2*(ca*x+sa*y)*H/(W*span*d)
 sy=-2*(-sa*x+ca*y)*sb/(span*d)
 target=np.array([u-.017,v,z]);view=np.array([sa*cb,-ca*cb,sb]); eye=target+view/.18
 return dict(width=W,height=H,yaw=yaw,pitch=pitch,span=span,cam=dict(yaw=a,pitch=b,span=span,x=sx,y=sy,z=z,trackRoot=True),
  eye=eye.tolist(),target=target.tolist(),sensor_width=36.,lens=36*H/(.18*span*W),shift_x=-sx/2,shift_y=-sy/2*H/W,view=view.tolist())
if __name__=='__main__':
 (B/'camera.json').write_text(json.dumps({k:camera(k)for k in DEFAULT},indent=1),'utf8')
