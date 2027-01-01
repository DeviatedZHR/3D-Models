"""Motion-dependent B1 sleeve fit and secondary response. Reuses the original
V52.9 unilateral fit fields and V54.1 sealFinish.py damping/contact model.
Only local B1 actions are copied. Neutral shape geometry is never modified.
"""
def follow554(s, arm, start, end, fits=True):
 import bpy, numpy as np
 assert bpy.context.scene == s and s.get('trial')=='B1' and len(arm.data.bones)==156
 assert 171 < start < end and s.render.fps==24
 saved=s.frame_current
 ids={o.get('id524'):o for o in s.objects if o.type=='MESH' and not o.hide_render}
 names=['Spine','Neck','UpperArm_1.L','Forearm_1.L','Wrist.L','UpperArm_1.R','Forearm_1.R','Wrist.R']
 frames=np.arange(start,end+1);n=len(frames)
 def pose(f):
  s.frame_set(int(f))
  ob=arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
  p=ob.pose.bones
  h=np.array([ob.matrix_world@p['DEF-'+k].head for k in names],float)*1000.
  # Use torso-relative arm lift for fit. Nodding and bowing alone do not release the sleeve.
  down=(ob.matrix_world@p['DEF-Chest'].matrix).to_quaternion()@p['DEF-Chest'].bone.matrix_local.to_quaternion().inverted()
  local=down.inverted()@(p['DEF-Forearm_1.R'].head-p['DEF-UpperArm_1.R'].head)
  return h,float(np.degrees(np.arccos(np.clip(-local.z/local.length,-1.,1.))))
 def ramp(x):
  t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
 try:
  neutral,idle=pose(171)
  rows=[pose(f) for f in frames]
  h=np.stack([a for a,b in rows]);lift=np.array([b for a,b in rows])
  base=h[:,0];lean=(h[:,1]-base)[:,1]-(neutral[1,1]-neutral[0,1])
  wrists=np.mean(h[:,[4,7],1],axis=1)-base[:,1]
  flex=np.mean(h[:,[3,6],2],axis=1)-base[:,2]
  gate=ramp((base[:,2]-1006)/31)
  drive=-1.33*lean-.117*np.gradient(wrists)-.08*np.gradient(flex)
  y=v=0.;r=[]
  for aim in np.clip(drive,-20.,20.):
   for _ in range(4):
    v+=(.165*(aim-y)-.44*v)*.25;y+=v*.25
   r.append(y)
  sway=.00084*15*np.tanh(np.array(r)/15)*gate*ramp(np.arange(n)/4)*ramp(np.arange(n)[::-1]/3)
  twist=.0058*np.tanh((h[:,2,1]-h[:,5,1])/7)*gate
  press=ramp((np.max(h[:,[3,6],2],axis=1)-1365)/83)
  # In the source wave V523_RelaxFit + the opposite-side correction sum to one.
  # F073..084: the right upper arm sweeps from 28 to 104.8 degrees.
  release=np.clip((lift-max(idle,28.))/(104.8-28.),0.,1.)
  signals={'上臂抬高的接触量':press,'躯干及上肢 · 阻尼跟随':sway,'肩线扭转 · 两侧反向':twist}
  groups={}
  for o in s.objects:
   if o.type!='MESH' or o.hide_render:continue
   for m in o.modifiers:
    if m.type!='NODES' or not m.node_group:continue
    g=m.node_group
    if not g.name.startswith('V54.1 · '):continue
    values={nd.outputs[0].path_from_id('default_value'):signals[nd.label] for nd in g.nodes if nd.type=='VALUE' and nd.label in signals}
    if values:groups[g]=values
  assert len(groups)==4, [g.name for g in groups]
  if fits:
   for code in ('0937','0938','0939','0940','0941','0942','0943','0956'):
    keys=ids[code].data.shape_keys
    vals={keys.key_blocks['V523_RelaxFit'].path_from_id('value'):1.-release}
    left=keys.key_blocks.get('529 · 左臂保留垂放')
    if left:vals[left.path_from_id('value')]=release
    groups[keys]=vals
  other={g for sc in bpy.data.scenes if sc!=s for o in sc.objects if o.type=='MESH'
         for g in [o.data.shape_keys]+[m.node_group for m in o.modifiers if m.type=='NODES']}
  assert not set(groups).intersection(other)
  copies={};added=[];signatures=[]
  for owner,vals in groups.items():
   ad=owner.animation_data
   assert ad and ad.action and not ad.nla_tracks
   orig=ad.action;sid=ad.action_slot.identifier
   if orig not in copies:
    orig.use_fake_user=True
    new=orig.copy();new.name='N1 · '+orig.name.replace('V54.1 · ','').replace('Action','')
    added.append(new.name);copies[orig]=new
    slot=next(sl for sl in new.slots if sl.identifier==sid)
    bag=new.layers[0].strips[0].channelbag(slot)
    assert len(bag.fcurves)==len(vals)
    for fc in bag.fcurves:
     q=vals[fc.data_path];assert np.isfinite(q).all()
     kk=fc.keyframe_points;last=len(kk)
     assert kk[-1].co.x<=354. and len(fc.modifiers)==0
     # Preserve the incoming half of every Bezier segment even at the old endpoint.
     before=[(x.handle_left.copy(),x.handle_right.copy()) for x in kk]
     old=np.array([fc.evaluate(t*.5) for t in range(709)])
     anchor=fc.evaluate(354)
     kk.add(n+1)
     for i,(lh,rh) in enumerate(before):
      p=kk[i];p.handle_left_type=p.handle_right_type='FREE';p.handle_left=lh;p.handle_right=rh
     for j,value in enumerate([anchor,*q]):
      p=kk[last+j];p.co=(int(start)-1+j,float(value));p.interpolation='LINEAR'
     fc.update()
     assert np.array_equal(old,[fc.evaluate(t*.5) for t in range(709)])
     assert np.max(np.abs(q-[fc.evaluate(int(t)) for t in frames]))<1e-6
    signatures.append((orig.name,new.name))
   ad.action=copies[orig];ad.action_slot=next(sl for sl in ad.action.slots if sl.identifier==sid)
   owner.update_tag()
  def bounds(v):return [float(np.min(v)),float(np.max(v))]
  out=dict(first=int(start),last=int(end),contact=bounds(press),hem_mm=bounds(sway*1000),twist_mm=bounds(twist*1000),
    upper_arm_deg=bounds(lift),release=bounds(release) if fits else None,added=added,actions=signatures,old_half_frames=709)
  print('N1 follow',out,flush=True)
  return out
 finally:
  s.frame_set(saved);bpy.context.view_layer.update()
