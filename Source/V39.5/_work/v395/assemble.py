from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
def channels(r):
 a=r.animation_data.action
 return {(c.data_path,c.array_index):c for l in a.layers for st in l.strips for g in st.channelbags for c in g.fcurves}
def feet(k):return ('IK-Foot.' in k[0] or 'POLE-Thigh.' in k[0])
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def flush(r):
 a=r.animation_data.action;sl=r.animation_data.action_slot;r.animation_data.action=None;r.animation_data.action=a;r.animation_data.action_slot=sl;r.update_tag()
def write(n):
 at(701);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(v/(n+'.blend')),compress=True,relative_remap=False)
if 'fast' not in args:
 s=load(v.parent/'v385/studio2.blend')
 ref={k:[fc.evaluate(i) for i in range(701,1277)] for k,fc in channels(s.objects['RIG_FEMEND']).items() if feet(k)}
 s=load(v.parent/'v385/B.blend');at(701);r=s.objects['RIG_FEMEND'];a=r.animation_data.action;a.use_fake_user=True
 sl=r.animation_data.action_slot.handle;r.animation_data.action=a.copy();r.animation_data.action_slot=next(k for k in r.animation_data.action.slots if k.handle==sl);r.animation_data.action.name='39.5 D · 身体跟踪与接触修正 / 701-1276'
 print('lap',str(mod('lap/adapt')['apply'](s))[:450],flush=True)
 for k,c in channels(r).items():
  if not feet(k) or k not in ref:continue
  pt=c.keyframe_points;arr=np.empty((len(pt),2),'f');pt.foreach_get('co',arr.ravel());t=arr[:,0]
  w=(1-smooth((t-876)/8)+smooth((t-1091)/6))*(t>=701)*(t<=1276)
  arr[:,1]+=w*(np.array(ref[k])[np.clip(t.astype(int)-701,0,575)]-arr[:,1]);pt.foreach_set('co',arr.ravel());c.update()
 flush(r);print('foot',list(ref),flush=True)
 print('arm',mod('arm/adapt')['apply'](s,report=v/'shoulder.json'),flush=True)
 print('strain',str(mod('arm/compress')['apply'](s))[:260],flush=True)
 write('prehand')
else:s=load(v/'prehand.blend')
r=s.objects['RIG_FEMEND']

print('hand',mod('hand/adapt')['apply'](s),flush=True)
cc=channels(r);save('anchorD',{i:[cc['pose.bones["TORSO-Spine"].location',j].evaluate(i)*sg for j,sg in [(0,1),(2,-1)]] for i in range(701,1277)})
s['39.5 · 分层']='B 姿态 + 踝支撑 + 座椅与屈髋 + 肩袖应力 + 接触手势';write('base')
