"""Append the extension clips to the V47 timeline."""
from pathlib import Path
import json,bpy,numpy as np
from mathutils import Matrix
P=Path(__file__).resolve().parents[1]/'Motion'
baseclips=json.loads((P/'clips.json').read_bytes())
clips=[dict(**c,folder='Blind')for c in json.loads((P.parent/'Blind/clips.json').read_bytes())]
rig=json.loads((P/'rig156.json').read_bytes())
def spans():
 out=[];start=3375
 for c in clips:
  assert c['fps']==24
  out.append(start)
  start+=c['frames']+10
 return out
def curves(obj):
 ad=obj.animation_data
 if not ad or not ad.action:return {}
 return {(f.data_path,f.array_index):f for l in ad.action.layers for t in l.strips for b in t.channelbags if b.slot_handle==ad.action_slot.handle for f in b.fcurves}
def add_samples(f,ts,y,cuts):
 k=f.keyframe_points;n=len(k)
 if n:
  assert k[-1].co.x < ts[0]
  k[-1].interpolation='CONSTANT'
  old=np.empty((n,2),'f');k.foreach_get('co',old.ravel())
  types=np.empty(n,'i');k.foreach_get('interpolation',types)
 else:
  old=np.empty((0,2),'f');types=np.empty(0,'i')
 E=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items
 flag=np.full(len(ts),E['LINEAR'].value,'i')
 flag[cuts]=E['CONSTANT'].value
 k.add(len(ts))
 k.foreach_set('co',np.concatenate([old,np.stack((ts,y),axis=1).astype('f')]).ravel())
 k.foreach_set('interpolation',np.concatenate([types,flag]))
 f.update()
def control_stream():
 ns=None;ps=[];qs=[]
 for c in clips:
  with np.load(P.parent/c['folder']/'control'/(c['id']+'.npz'))as v:
   names=v['names'].tolist()
   if ns is None:ns=names
   assert ns==names and len(v['pos'])==c['frames']
   ps.append(v['pos']);qs.append(v['quat'])
 return ns,np.concatenate(ps),np.concatenate(qs)
def world(a,rest):
 # Web samples hold XYZW skin delta and posed world pivot, not the skin translation column.
 x,y,z,w=np.moveaxis(a[:,:,:4].astype('d'),-1,0)
 R=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),
             2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),
             2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],axis=-1).reshape(a.shape[:2]+(3,3))
 T=np.tile(np.eye(4),(*a.shape[:2],1,1))
 T[:,:,:3,:3]=R@rest[:,:3,:3]
 T[:,:,:3,3]=a[:,:,4:]
 return T
def get_binary(c):
 return np.fromfile(P.parent/c['folder']/(c['id']+'.bin'),'<f4').reshape(c['frames'],len(rig),7)
def game_stream(r):
 ns=[b['name']for b in rig]
 par=np.array([max(0,b['parent'])for b in rig])
 rest=np.array([np.asarray(r.data.bones[n].matrix_local)for n in ns])
 invBind=np.linalg.inv(rest)@rest[par]
 ps=[];qs=[]
 for c in clips:
  W=world(get_binary(c),rest)
  M=invBind@np.linalg.inv(W[:,par])@W
  M[:,0]=np.linalg.inv(rest[0])@W[:,0]
  q=np.array([Matrix(x[:3,:3].tolist()).to_quaternion()[:] for x in M.reshape(-1,4,4)]).reshape(len(M),len(rest),4)
  for t in range(1,len(q)):q[t][(q[t]*q[t-1]).sum(1)<0]*=-1
  ps.append(M[:,:,:3,3]);qs.append(q)
 return ns,np.concatenate(ps),np.concatenate(qs)
def extend(s,game,shadow=False):
 s.frame_set(1)
 r=s.objects['47 · 运行姿态参考 156' if shadow else 'Keystone' if game else 'RIG_FEMEND']
 ns,pos,quat=game_stream(r)if game else control_stream()
 starts=spans()
 ts=np.concatenate([np.arange(a,a+c['frames'])for a,c in zip(starts,clips)])
 cuts=np.flatnonzero(np.diff(ts)>1)
 ad=r.animation_data
 bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
 existing=curves(r);written=set()
 for i,n in enumerate(ns):
  pb=r.pose.bones[n]
  assert pb.rotation_mode=='QUATERNION' or n.startswith('POLE-'),(n,pb.rotation_mode)
  for prop,vals in [('location',pos[:,i]),('rotation_quaternion',quat[:,i])]:
   if not game and (prop=='location' and not n.startswith(('IK-','POLE-','TORSO-'))or prop=='rotation_quaternion' and n.startswith('POLE-')):continue
   path=pb.path_from_id(prop)
   for j,y in enumerate(vals.T):
    key=(path,j);f=existing.get(key)
    if f is None:
     fallback=float(getattr(pb,prop)[j])
     if np.max(np.abs(y-fallback))<1.e-8:continue
     assert game,key
     f=bag.fcurves.new(path,index=j,group_name=n)
     f.keyframe_points.insert(1,fallback)
    add_samples(f,ts,y,cuts);written.add(key)
 for key in existing.keys()-written:
  path,j=key
  if 'Wing' in path:v=float(j==0)
  elif 'ShoulderSticky' in path:v=1.
  else:raise RuntimeError(('unmapped existing channel',key))
  add_samples(existing[key],[int(ts[0])],[v],[])
 if shadow:
  r.update_tag();bpy.context.view_layer.update();return starts
 # All V44 Fit and action-expression tails are neutral in the source. Guarantee zero where needed.
 for x in [*bpy.data.shape_keys,s.objects['37 · 表情与视线']]:
  for f in curves(x).values():
   if not f.keyframe_points:continue
   assert f.keyframe_points[-1].co.x < ts[0] and not f.modifiers and f.extrapolation=='CONSTANT'
   if f.evaluate(int(ts[0]))!=0:
    add_samples(f,[int(ts[0])],[0.],[])
  x.update_tag()
 for c,start in zip(clips,starts):
  tag='留出'if c['split']=='holdout' else '复测'
  s.timeline_markers.new(f"48 · {tag} / {c['label']} / {c['frames']}f",frame=start)
 r.animation_data.action.name='48 · 全部动捕及压力姿态'
 r.update_tag();s.frame_end=int(ts[-1]);s.frame_set(1);bpy.context.view_layer.update()
 return starts
