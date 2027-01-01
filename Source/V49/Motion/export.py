from pathlib import Path
import sys, json, bpy, numpy as np
from mathutils import Matrix
p=Path(__file__).resolve().parent
base=p.parent
options=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
target=p
if '--output' in options:
 j=options.index('--output');target=Path(options[j+1]).resolve();del options[j:j+2]
if '--master' in options:
 j=options.index('--master');master=Path(options[j+1]).resolve();del options[j:j+2]
else:
 master=base/'Model/Blender/master.blend'
if target==p:
 raise ValueError('Specify a new --output with control channels')
bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
s.frame_set(1)
r=s.objects['RIG_FEMEND']
m=json.loads((base/'Rig/rig156.json').read_bytes())
A=np.load(base/'Rig/bind.npz')
bn=A['names'].tolist()
def clean(x):
 a,b,c=np.linalg.svd(x[...,:3,:3])
 x[...,:3,:3]=a@c
 return x
def snapshot():
 return np.array([np.array(r.matrix_world@r.pose.bones[n].matrix) for n in bn])
W0=clean(A['rest'].copy())
bind_delta=float(np.max(abs(clean(snapshot())-W0)))
print('Bind delta',bind_delta,flush=True)
if bind_delta>0.00002:raise ValueError('Reference binding is inconsistent')
piv=np.array([d['pivot']for d in m])
parents=[d['parent']for d in m]
common=[i for i,b in enumerate(m) if b['name'] in bn]
indices=[bn.index(m[i]['name'])for i in common]
helpers=[i for i in range(1,len(m)) if i not in common]
assert len(common)==len(bn)
if not r.animation_data:r.animation_data_create()
r.animation_data.action=None
for track in r.animation_data.nla_tracks:track.mute=True
for side in 'LR':
 r.pose.bones['Properties_Character_Human']['ShoulderSticky.'+side]=1.
for ob in s.objects:
 if ob.type=='MESH' or ob.type=='CURVE':
  ob.hide_viewport=True
for key in bpy.data.shape_keys:
 if key.animation_data and key.animation_data.action:
  key.animation_data.action=None
for l in s.objects:
 if l.name.startswith('37 · 表情与视线') and l.animation_data:
  l.animation_data.action=None
s.frame_set(1)
L=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
def bake(label,ns,P,Q):
 ac=bpy.data.actions.new(label)
 slot=ac.slots.new(id_type='OBJECT',name=r.name)
 bag=ac.layers.new('Motion').strips.new(type='KEYFRAME').channelbags.new(slot)
 times=np.arange(len(P))+1
 def channel(n,f,v):
  for j,col in enumerate(v.T):
   c=bag.fcurves.new('pose.bones["'+n+'"].'+f,index=j,group_name=n)
   k=c.keyframe_points;k.add(len(times));k.foreach_set('co',np.column_stack([times,col]).astype('f').ravel());k.foreach_set('interpolation',np.full(len(times),L,'i'));c.update()
 for i,n in enumerate(ns):
  r.pose.bones[n].rotation_mode='QUATERNION'
  if n.startswith(('IK-','POLE-','TORSO-')):channel(n,'location',P[:,i])
  if not n.startswith('POLE-'):channel(n,'rotation_quaternion',Q[:,i])
 r.animation_data.action=ac;r.animation_data.action_slot=slot;r.update_tag()
 bpy.context.view_layer.update()
 X=[]
 for t in times:
  s.frame_set(int(t))
  X.append(snapshot())
 return clean(np.array(X))
def export(key):
 a=np.load(target/'control'/(key+'.npz'))
 X=bake(key,a['names'].tolist(),a['pos'],a['quat'])
 assert np.isfinite(X).all()
 # D maps bind-space world positions into current world positions in Blender metres.
 D=np.tile(np.eye(4),(len(X),len(m),1,1))
 D[:,common]=X[:,indices]@np.linalg.inv(W0[indices])
 D[:,0,:2,3]=X[:,bn.index('DEF-Spine'),:2,3]-piv[1,:2]
 for i in helpers:
  assert 0<=parents[i]<i
  D[:,i]=D[:,parents[i]]
 q=np.array([Matrix(x[:3,:3].tolist()).to_quaternion()[:] for x in D.reshape(-1,4,4)]).reshape(len(X),len(m),4)
 q=np.roll(q,-1,axis=-1)
 for t in range(1,len(q)):q[t][(q[t]*q[t-1]).sum(1)<0]*=-1
 head=D[:,:,:3,3]+(D[:,:,:3,:3]@piv[None,:,:,None])[...,0]
 anim=np.concatenate([q,head],axis=-1).astype('<f4')
 assert np.isfinite(anim).all()
 if (target/(key+'.bin')).exists():raise FileExistsError(key)
 anim.tofile(target/(key+'.bin'))
 print(key,anim.shape,head[:,1].min(0),head[:,1].max(0),flush=True)
for rec in json.loads((target/'clips.json').read_bytes()):
 if not options or rec['id'] in options:export(rec['id'])
