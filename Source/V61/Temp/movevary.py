from pathlib import Path
exec(Path('V61/Tools/base.py').read_text('utf8'))
exec(tool('mesh'))
code=Path('V61/Tools/check56.py').read_text('utf8')
import sys
src0=tool('move61');target=src.animation_data.nla_tracks
# Reuse the exact animated curves while testing the influence of distributed clavicle yaw.
exec(src0);m=install_move61()
A=src.pose.bones
sn=target[-1].strips[0]
curves=sn.action.layers[0].strips[0].channelbag(sn.action_slot).fcurves
saved={n:[c for c in curves if c.data_path==A[n].path_from_id('rotation_quaternion')]for n in ['左肩','左腕']}
for n,c in saved.items():assert len(c)==4,n
raw={n:np.array([[v.co.y for v in c.keyframe_points]for c in l]).T for n,l in saved.items()}
Q=Quaternion;y=Vector((0,1,0))
basis=lambda n:A[n].bone.matrix_local.to_quaternion()
def loc(n,q):return (basis(n).inverted()@q@basis(n)).normalized()
def world(n,i):return basis(n)@Q(raw[n][i])@basis(n).inverted()
for yaw,pitch,roll in [(35,0,0),(28,-3,0),(28,3,0),(28,0,3),(28,0,-3),(30,-1.6,0),(12,0,0)]:
 ups={'左肩':[],'左腕':[]}
 for i in range(336):
  t=min(1.,max(0.,(i-96)/36));u=t**3*(10.-15*t+6*t*t)
  sh=world('左肩',i);arm=world('左腕',i)
  sn1=Q(y,radians(pitch*u))@Q(z,radians(roll*u))@sh
  combined=Q(z,radians((yaw-24)*u))@sh@arm
  ups['左肩'].append(tuple(loc('左肩',sn1)));ups['左腕'].append(tuple(loc('左腕',sn1.inverted()@combined)))
 for n,v in ups.items():
  for c,r in zip(saved[n],np.array(v).T):c.keyframe_points.foreach_set('co',np.column_stack((np.arange(len(r)),r)).astype('f').ravel());c.update()
 sn.action.update_tag();src.update_tag()
 out=[]
 for f in range(5014,5034):
  sample(f)
  v,t=surface('0943');w,u=surface('0940')
  hits=bvh(v,t).overlap(bvh(w,u));sel=[(a,b)for a,b in hits if np.linalg.norm(v[t[a]][:,None]-w[u[b]][None],axis=-1).min()>1.e-6]
  if len(sel):out.append(f)
 print(yaw,pitch,roll,out,flush=True)
