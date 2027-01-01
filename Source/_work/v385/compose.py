"""Build separate editable actions, a continuous audition timeline and the physics input from identical sampled transforms."""
import bpy,json,sys,numpy as np,runpy
from pathlib import Path
p=Path(__file__).resolve().parent
opt=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(next(f for f in [p/'source.blend',p.parent/'v39/base.blend'] if f.exists())),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];eyes=s.objects['37 · 表情与视线'];rig=r.pose.bones
s.frame_set(25)
bpy.context.preferences.filepaths.save_version=0
s.render.fps=24;s.render.fps_base=1
D={f.stem:dict(np.load(f)) for f in (p/'clips').glob('*.npz') if f.with_suffix('.json').exists()}
ns=list(D['walk']['names']);assert all(list(a['names'])==ns for a in D.values())
P=lambda:np.array([rig[n].location[:]for n in ns]);Q=lambda:np.array([rig[n].rotation_quaternion[:]for n in ns])
wristLocal=np.linalg.inv((np.array(rig["IK-Wrist.L"].matrix)@np.linalg.inv(np.array(rig["IK-Wrist.L"].matrix_basis)))[:3,:3]) @ [1.,0.,0.]
rest=(P(),Q());s.frame_set(1);A=(P(),Q());s.frame_set(25)
for n in ns:rig[n].rotation_mode='QUATERNION'
orig=r.animation_data.action;orig.use_fake_user=True;eyeold=eyes.animation_data.action;eyeold.use_fake_user=True
L=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
def create(label,pos,quat,start,info=None):
 ac=bpy.data.actions.new(label);ac.use_fake_user=True
 slot=ac.slots.new(id_type='OBJECT',name=r.name)
 bag=ac.layers.new('Motion').strips.new(type='KEYFRAME').channelbags.new(slot)
 if info:ac['BVH']=info['bvh'];ac['source_frames']=str((info['source_inclusive_start_zero_based'],info['source_inclusive_end_zero_based']));ac['native_dt']=info['raw_dt']
 times=np.arange(len(pos))+start
 def channel(n,f,v):
  for j,col in enumerate(v.T):
   c=bag.fcurves.new('pose.bones["'+n+'"].'+f,index=j,group_name=n)
   k=c.keyframe_points;k.add(len(times));k.foreach_set('co',np.column_stack([times,col]).astype('f').ravel());k.foreach_set('interpolation',np.full(len(times),L,'i'));c.update()
 q=quat.copy()
 for i in range(1,len(q)):q[i][(q[i-1]*q[i]).sum(1)<0]*=-1
 for i,n in enumerate(ns):
  if n.startswith(('IK-','POLE-','TORSO-')):channel(n,'location',pos[:,i])
  if not n.startswith('POLE-'):channel(n,'rotation_quaternion',q[:,i])
 return ac
def activate(o,a):
 o.animation_data.action=a;o.animation_data.action_slot=a.slots[0]
def save(name):
 s.frame_set(701);bpy.ops.wm.save_as_mainfile(filepath=str(p/(name+'.blend')),compress=True,relative_remap=False)
def jfile(x,obj):(p/(x+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
labels={'walk':'行走','wave':'左手挥手','bow':'鞠躬','sit':'坐下','rise':'起身','sitidle':'坐姿待机','idle':'待机'}
seq={'wave':('waveclose',719),'bow':('bow',813),'sit':('sit',900),'sitidle':('sitidle',965),'rise':('rise',1029),'walk':('startstop',1092)}
lib={}
for variant in ['B','C']:
 for name,data in sorted(D.items()):
  inf=json.loads((p/'clips'/(name+'.json')).read_text('utf8'))
  a=create('38.5 '+variant+' · '+labels.get(name,name)+' / '+name,data[variant+'pos'],data[variant+'quat'],701,inf)
  a['variant']=variant;lib[a.name]=[a['BVH'],a['source_frames']]
jfile('actions',lib)
for k in list(s.timeline_markers):
 if k.frame>=701:s.timeline_markers.remove(k)
for v in ['B','C']:
 Ps=np.zeros((576,len(ns),3));Qs=np.zeros((576,len(ns),4));idx=0;spans={}
 def insert(frame,po,qu):
  global idx
  f=frame-701
  if idx>0:
   x0=Ps[idx-1];q0=Qs[idx-1];q1=qu[0].copy();q1[(q0*q1).sum(1)<0]*=-1
   for j in range(idx,f):
    t=(j-idx+1)/(f-idx+1);t=t*t*(3-2*t)
    Ps[j]=(1-t)*x0+t*po[0];mid=(1-t)*q0+t*q1;Qs[j]=mid/np.linalg.norm(mid,axis=1,keepdims=True)
    if v=='C' and frame in (813,900):
     Ps[j,ns.index('IK-Wrist.L')]+=wristLocal*({813:0.026,900:0.128}[frame]*4*t*(1-t))
  assert f>=idx and len(po)+f<=576
  idx=f+len(po);Ps[f:idx]=po;Qs[f:idx]=qu
 insert(701,A[0][None],A[1][None])
 for title,(name,frame)in seq.items():
  dat=D[name];po=dat[v+'pos'].copy();qu=dat[v+'quat'].copy()
  insert(frame,po,qu)
  spans[title]=[frame,idx+700]
  if v=='C':s.timeline_markers.new('38.5  /  '+labels[title],frame=frame)
 Ps[idx:]=Ps[idx-1];Qs[idx:]=Qs[idx-1]
 ac=create('38.5 '+v+' · 连续体态 / 24fps',Ps,Qs,701);activate(r,ac)
 anchor=Ps[:,ns.index('TORSO-Spine')][:,[0,2]]*[1.,-1.]
 jfile('anchor'+v,{str(i+701):list(a)for i,a in enumerate(anchor)});jfile('spans',spans)
 eyes.animation_data.action=None
 for param,marks in {'blink':[(711,0),(713,1),(717,0),(778,0),(780,1),(784,0),(808,0),(811,1),(815,0),(868,0),(871,1),(875,0),(903,0),(905,1),(909,0),(987,0),(989,1),(993,0),(1033,0),(1035,1),(1039,0),(1102,0),(1104,1),(1108,0),(1193,0),(1196,1),(1200,0),(1252,0),(1255,1),(1259,0)],'smile':[(717,0),(739,.68),(775,.55),(810,.12),(867,.24),(896,.10),(946,.42),(1023,.10),(1090,.3)],'gazeX':[(715,.14),(744,-.17),(781,.12),(810,0),(878,.12),(920,0),(1008,0),(1090,.27),(1205,-.1)],'gazeY':[(710,0),(813,-.1),(839,-.30),(865,0),(902,-.21),(935,-.38),(965,0),(1030,-.3),(1070,0)]}.items():
  for f,w in [(701,0)]+marks+[(1276,0)]:eyes[param]=float(w);eyes.keyframe_insert(data_path='["'+param+'"]',frame=f)
 eyes.animation_data.action.name='38.5 '+v+' · 视线补充'
 s.frame_start=701;s.frame_end=1276;s.name='01 · 38.5 '+v+' · 动捕试映'
 for f in [701,745,835,941,986,1060]:
  s.frame_set(f)
  print(v,f,'error',abs(P()-Ps[f-701]).max(), 'hips',np.round(rig['TORSO-Spine'].head,3),flush=True)
 if v=='B':
  if 'nob' not in opt:save('B')
 else:
  save('craw');runpy.run_path(str(p/'contact/garments.py'))['adapt'](s,spans);save('base')
print('actions',len(lib),spans)
