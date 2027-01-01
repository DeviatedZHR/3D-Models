"""Rebuild three retimed motions as a temporary, independent validation copy."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
assert tag in ('W2','W3','W4','W5') and mode=='read'
variant='D'+tag
template=bpy.data.texts['W1 · 重新解算.py'].as_string()
dest=base/('Temp/基石少女-V61-'+variant+'.blend')
assert not dest.exists()
tests=json.loads((base/'Audit/manual-W2.json').read_bytes());sha=hashlib.sha256(path.read_bytes()).hexdigest()
assert sha==json.loads((base/('Audit/build-'+tag+'.json')).read_bytes())['sha256']
f=5400;poses=[];record=[]
for k in ('turn','crouch','arms'):
 ref=tests[k];start=ref['start'];n=ref['n'];scale=ref['scale']
 owners=[src,carrier]+[obj(j).data.shape_keys for j in ['0010','0012','0422','0423']]
 for ob in owners:
  ad=ob.animation_data
  st=next(t.strips[0]for t in ad.nla_tracks if len(t.strips) and abs(t.strips[0].frame_start-start)<.01)
  t=ad.nla_tracks.new()
  new=t.strips.new('复测 '+k,f,st.action);new.action_slot=st.action_slot;new.extrapolation='NOTHING'
  new.action_frame_start=st.action_frame_start;new.action_frame_end=st.action_frame_end
  new.frame_start=f;new.scale=scale
  assert int(new.frame_end-f)+1==n,(ob.name,new.frame_end,n)
 s.frame_end=f+n;s.frame_preview_end=f+n-1;s.frame_preview_start=f
 scope={};exec(template,scope);result=scope['result61']
 for key,srcname in [('hem','hem'),('silk','ribbon'),('wing','wing')]:
  if key!='silk':assert ref[key]==result[srcname],(k,key)
  else:print('silk',result['ribbon'],flush=True)
 r=np.array(result['root'])
 print(k,'start',f,'n',n,r.min(0),r.max(0),flush=True)
 def soft(x):
  w=np.exp(-.5*(np.arange(-11,12)/3.9)**2);w/=w.sum()
  return np.convolve(np.pad(x,(11,11),mode='edge'),w,mode='valid')
 path0=np.stack([soft(col) for col in r.T],axis=1)
 for i,(u,b,h) in enumerate(path0):
  v=smooth(i/(n-1))
  if k=='turn':yaw=26.-50.*v;span=2.035;target=(u,b-.011,.846);el=6.2+2.*v
  if k=='crouch':yaw=35.+33.*v;span=1.987+.73*h;target=(.0,.009+.49*b,.842+.51*h);el=6.7
  if k=='arms':yaw=-24.+46.*v;span=2.22-.056*v;target=(0.,-.015,.924);el=3.8+1.2*v
  d=5.86;y=radians(yaw);e=radians(el)
  t=Vector(target);eye=t+Vector((sin(y)*cos(e),-cos(y)*cos(e),sin(e)))*d
  rot=(t-eye).to_track_quat('-Z','Y')
  poses.append((list(eye),list(rot),36*d/span))
 record.append(dict(name=k,start=f,end=f+n-1,base=start,scale=scale,n=n));f+=n
o=bpy.data.objects.new('W1 · 三段变速',bpy.data.cameras.new('W1 · 三段变速'));s.collection.objects.link(o)
o.data.type='PERSP';o.data.sensor_fit='VERTICAL';o.data.sensor_height=36.;o.data.display_size=.12;o.rotation_mode='QUATERNION'
strip_action(o,'变速 / 跟随',dict(location=[p[0]for p in poses],rotation_quaternion=[p[1]for p in poses]),5400)
strip_action(o.data,'变速 / 视角',dict(lens=[[p[2]]for p in poses]),5400)
s.timeline_markers.new('三段变速',frame=5400).camera=o
s.camera=o;s.frame_preview_start=5400;s.frame_preview_end=f-1
s.render.resolution_x=840;s.render.resolution_y=960
sample(5400);bpy.context.preferences.filepaths.save_version=0
assert bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)=={'FINISHED'}
meta=dict(source=sha,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),cameras={'full':o.name},paths={'full':poses},samples=record)
(base/('Audit/build-'+variant+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
print('completed',record,flush=True)
