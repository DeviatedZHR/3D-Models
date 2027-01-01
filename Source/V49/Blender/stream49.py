"""Rebuild a single game-skeleton Action directly from a 156-bone take.
The V48 world-to-local convention comes from Studio/tracks.py. No V48 files are loaded.
"""
from common49 import *
from mathutils import Matrix
def world(a,rest):
 x,y,z,w=np.moveaxis(a[:,:,:4].astype('d'),-1,0)
 R=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),
             2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),
             2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],axis=-1).reshape(a.shape[:2]+(3,3))
 T=np.tile(np.eye(4),(*a.shape[:2],1,1))
 T[:,:,:3,:3]=R@rest[:,:3,:3]
 T[:,:,:3,3]=a[:,:,4:]
 return T
def install(scene,clip,ts,binary=None):
 catalog=read(root/'Motion/catalog.json')
 path=root/'Rig/rig156.json'
 if digest(path)!=catalog['rig_sha256']:raise ValueError('Rig and motion manifest differ')
 bones=read(path)
 take=next((c for c in catalog['clips'] if c['id']==clip),None)
 p=Path(binary).resolve() if binary else root/take['path']
 frozen=take is not None and digest(p)==take['sha256']
 if not binary and not frozen:raise ValueError('Motion changed: recalculate the clothing and joint layers, or preview this file via --binary --raw')
 r=scene.objects['Keystone']
 ns=[b['name'] for b in bones]
 a=np.fromfile(p,'<f4').reshape(len(ts),len(bones),7)
 if not np.isfinite(a).all() or np.max(abs(np.linalg.norm(a[:,:,:4],axis=2)-1))>.005:raise ValueError('Invalid XYZW samples')
 par=np.array([max(0,b['parent']) for b in bones])
 rest=np.array([np.asarray(r.data.bones[n].matrix_local)for n in ns])
 invBind=np.linalg.inv(rest)@rest[par]
 W=world(a,rest)
 M=invBind@np.linalg.inv(W[:,par])@W
 M[:,0]=np.linalg.inv(rest[0])@W[:,0]
 quat=np.array([Matrix(x[:3,:3].tolist()).to_quaternion()[:]for x in M.reshape(-1,4,4)]).reshape(len(M),len(rest),4)
 for t in range(1,len(quat)):quat[t][(quat[t]*quat[t-1]).sum(1)<0]*=-1
 pos=M[:,:,:3,3]
 ad=r.animation_data_create()
 action=bpy.data.actions.new('49 · '+clip)
 slot=action.slots.new('OBJECT',r.name)
 layer=action.layers.new('Bone tracks')
 bag=layer.strips.new(type='KEYFRAME').channelbags.new(slot)
 ad.action=action;ad.action_slot=slot
 linear=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 authored={tuple(item) for item in read(rig/'game-channels.json')}
 for i,n in enumerate(ns):
  pb=r.pose.bones[n]
  if pb.rotation_mode!='QUATERNION':raise ValueError(n)
  for prop,vals in [('location',pos[:,i]),('rotation_quaternion',quat[:,i])]:
   path=pb.path_from_id(prop)
   for j,y in enumerate(vals.T):
    # Do not write synthetic near-zero tracks on V48 channels that were constant.
    if frozen and (path,j) not in authored:continue
    f=bag.fcurves.new(path,index=j,group_name=n)
    k=f.keyframe_points;k.add(len(ts))
    k.foreach_set('co',np.stack((ts,y),axis=1).astype('f').ravel())
    k.foreach_set('interpolation',np.full(len(ts),linear,'i'));f.update()
 r.update_tag()
 scene.timeline_markers.new('49 · '+clip,frame=int(ts[0]))
 scene.render.fps=24;scene.render.fps_base=1.
 print('DIRECT STREAM',clip,len(ts),len(ns),'bones',flush=True)
