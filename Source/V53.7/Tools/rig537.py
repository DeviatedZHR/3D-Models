from pathlib import Path
import bpy,sys,numpy as np,json,time
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]; P=R.parent;U=R/'Temp';A=R/'Audit'
C=bpy.context;B=bpy.data

import hashlib,zipfile,io,struct
from mathutils import Vector,Matrix,Quaternion
def pmx_data():
 # Read actual PMX bone table including tail modes, grant weights, axes and IK chains.
 c=np.load(P/'V52.9/Temp/ref/X.npz')
 for p in (Path.home()/'Downloads').glob('*终末地*小刻*茶叶味香皂*.zip'):
  with zipfile.ZipFile(p) as z:
   data=z.read(next(j for j in z.namelist() if j.lower().endswith('.pmx')))
  if hashlib.sha256(data).hexdigest()==str(c['sha']):break
 else:raise RuntimeError('PMX source fingerprint not found')
 a=io.BytesIO(data);a.seek(8);enc,ex,wv,tex,mt,bn,mb,rb=a.read(a.read(1)[0]);scale=float(c['scale'])/1000.
 def number(t):return struct.unpack('<'+t,a.read(struct.calcsize('<'+t)))[0]
 def i():return number('i')
 def s():return a.read(i()).decode('utf-8' if enc else 'utf-16le')
 def bi():return number({1:'b',2:'h',4:'i'}[bn])
 def vec():
  x,y,z=struct.unpack('<3f',a.read(12));return Vector((x,z,y))
 for _ in range(4):s()
 for _ in range(i()):
  a.seek(32+16*ex,1);mode=number('B');a.seek((bn,2*bn+4,4*bn+16,2*bn+40,4*bn+16)[mode]+4,1)
 a.seek(i()*wv,1)
 for _ in range(i()):s()
 for _ in range(i()):
  s();s();a.seek(65+2*tex+1,1);a.seek(1 if number('B') else tex,1);s();i()
 bones=[]
 for j in range(i()):
  name,en=s(),s();pt=vec()*scale
  parent=bi();level=i();flag=number('H')
  tail=bi() if flag&1 else vec()*scale
  grant=(bi(),number('f')) if flag&0x300 else None
  axis=vec() if flag&0x400 else None
  local=(vec(),vec()) if flag&0x800 else None
  if flag&0x2000:i()
  ik=None
  if flag&0x20:
   end=bi();num=i();angle=number('f')
   chain=[]
   for _ in range(i()):
    link=bi();lim=[list(vec()),list(vec())] if number('B')else None;chain.append([link,lim])
   ik=[end,num,angle,chain]
  assert name==c['n'][j] and parent==int(c['parents'][j]) and (Vector(c['loc'][j]*.001)-pt).length<1.e-5
  bones.append((name,en,pt,parent,level,flag,tail,grant,axis,local,ik))
 assert len(bones)==777
 return bones,str(c['sha'])
def mapping():
 out={'Root':'全ての親','DEF-Spine':'上半身','DEF-RibCage':'上半身1','DEF-Chest':'上半身2','DEF-Neck':'首','DEF-Head':'頭'}
 for lab,side in [('左','L'),('右','R')]:
  def add(a,b):out['DEF-'+a+'.'+side]=lab+b
  for a,b in [('Shoulder','肩'),('UpperArm_1','腕'),('UpperArm_2','腕捩'),('Forearm_1','ひじ'),('Forearm_2','手捩'),('Wrist','手首'),('Thigh_1','足D'),('Knee_1','ひざD'),('Foot','足首D'),('Toes','つま先')]:add(a,b)
  for finger,pm in zip(['Thumb','Index','Middle','Ring','Pinky'],'親人中薬小'):
   for j in range(3):add('Finger_'+finger+str(j+1),pm+'指'+'０１２３'[j+(finger!='Thumb')])
 return out
def calibration(bones,arm):
 q={b[0]:b[2] for b in bones};loc={b.name:b.head_local for b in arm.data.bones};corr={n:Matrix.Identity(3)for n in mapping()}
 for pm,side in [('左','.L'),('右','.R')]:
  for a,b,l,r in [('腕','ひじ','UpperArm_1','Forearm_1'),('ひじ','手首','Forearm_1','Wrist'),('手首','中指１','Wrist','Finger_Middle1'),('足','ひざ','Thigh_1','Knee_1'),('ひざ','足首','Knee_1','Foot'),('足首','つま先','Foot','Toes')]:
   d=q[pm+b]-q[pm+a];v=loc['DEF-'+r+side]-loc['DEF-'+l+side]
   corr['DEF-'+l+side]=d.rotation_difference(v).to_matrix()
  for u in ['UpperArm','Forearm']:corr['DEF-'+u+'_2'+side]=corr['DEF-'+u+'_1'+side]
  for name in corr:
   if name.startswith('DEF-Finger_')and name.endswith(side):corr[name]=corr['DEF-Wrist'+side]
 return corr
def create(sc,arm,mode,bones,sha,mp,corr):
 data=B.armatures.new(mode+' / 小刻 PMX')
 ob=B.objects.new(mode+' / 小刻 · 动作源',data)
 sc.collection.objects.link(ob);ob.matrix_world=arm.matrix_world.copy();ob['rig537']=mode;ob['pmx537']=True
 ob['sha256']=sha;ob['pmx_count']=777;ob['source']='小刻 PMX / 项目动作重定向'
 ob.hide_render=True;ob.show_in_front=True;data.display_type='STICK'
 C.view_layer.objects.active=ob;ob.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 coll=[data.collections.new(t)for t in ['01 · 主链','02 · IK 与扭转','03 · 小刻附属骨','04 · 校准 / RT537']]
 E=[];dest={b.name:b for b in arm.data.bones}
 main=set(mp.values())|{s+n for s in '左右'for n in ['足','ひざ','足首']}|{'下半身','腰'}
 links={14:15,15:16,16:17,17:18,22:23,23:24,24:25,26:27,27:28,28:29,31:33,33:36,34:36,36:39,37:39,39:47,57:59,59:62,60:62,62:65,63:65,65:73,755:756,756:757,759:760,760:761}
 for j,(n,en,pt,par,level,flag,tail,grant,axis,local,ik) in enumerate(bones):
  b=data.edit_bones.new(n);b.head=pt
  if j in links:end=bones[links[j]][2]
  elif isinstance(tail,int):end=bones[tail][2]if tail>=0 else pt
  else:end=pt+tail
  if (end-pt).length<1.e-5:end=pt+Vector((0,0,.011))
  b.tail=end
  if local is not None and local[1].length>.01 and (b.tail-b.head).normalized().cross(local[1]).length>.01:b.align_roll(local[1])
  b.use_deform=False
  b['pmx_index']=j;b['pmx_parent']=par;b['pmx_flags']=flag;b['pmx_layer']=level
  if en:b['pmx_en']=en
  if grant:b['pmx_grant']=grant[0];b['pmx_factor']=grant[1]
  if axis:b['pmx_axis']=list(axis)
  if local:b['pmx_local_x']=list(local[0]);b['pmx_local_z']=list(local[1])
  if ik:b['pmx_ik']=json.dumps(ik)
  coll[0 if n in main and not n.endswith('D') else 1 if j<82 or n.endswith(('D','EX')) else 2].assign(b)
  E.append(b)
 for j,entry in enumerate(bones):
  if entry[3]>=0:E[j].parent=E[entry[3]]
 for n,src in mp.items():
  b=data.edit_bones.new('RT537.'+n);b.parent=data.edit_bones[src]
  b.head=dest[n].head_local;b.tail=b.head+Vector((0,.018,0))
  rot=corr[n].transposed()@dest[n].matrix_local.to_3x3()
  b.tail=b.head+rot@Vector((0,.018,0));b.align_roll(rot.col[2])
  b.use_deform=False;b['target537']=n;coll[3].assign(b)
 for z in '左右':
  for n in ('足','ひざ','足首'):
   a=data.edit_bones[z+n+'D'];b=data.edit_bones[z+n]
   a.tail=a.head+(b.tail-b.head);a.roll=b.roll
  for n in ('腕捩','手捩'):
   a=data.edit_bones[z+n+'1'];b=data.edit_bones[z+n]
   a.tail=a.head+(b.tail-b.head);a.roll=b.roll
 bpy.ops.object.mode_set(mode='OBJECT')
 for c in coll[1:]:c.is_visible=False
 assert len(data.bones)==len(bones)+len(mp)
 ob.select_set(False);C.view_layer.objects.active=arm
 return ob
def sample(sc,arm):
 # Evaluate the existing action on an isolated copy of the deform rig, without cycling the garment stack.
 ss=B.scenes.new('RT537 transient');tmp=arm.copy();ss.collection.objects.link(tmp)
 C.window.scene=ss
 try:
  names=[b.name for b in arm.pose.bones];poses=[];locs=[]
  for f in range(172):
   ss.frame_set(f)
   arm0=tmp.evaluated_get(C.evaluated_depsgraph_get())
   poses.append([p.matrix.copy()for p in arm0.pose.bones])
   locs.append([p.location.copy()for p in arm0.pose.bones])
 finally:
  C.window.scene=sc;B.objects.remove(tmp,do_unlink=True);B.scenes.remove(ss)
 return names,np.array(poses,'d'),np.array(locs,'d')
def basis(arm,src,bones,mp,corr,saved):
 names,poses,locs=saved
 dest={b.name:np.array(b.matrix_local,'d')for b in arm.data.bones}
 S={b.name:np.array(b.matrix_local,'d')for b in src.data.bones}
 delta={};channels={};defs={}
 for n,source in mp.items():
  item=source[:-1]if source.endswith('D')else source
  delta[item]=poses[:,names.index(n),:3,:3]@np.linalg.inv(dest[n][:3,:3])@np.array(corr[n],'d')
 delta['頭']/=np.linalg.norm(delta['頭'],axis=1,keepdims=True)
 delta['下半身']=delta['上半身']
 # All non-driven PMX elements preserve their own parents' transforms.
 def get(n):
  if n is None:return np.tile(np.eye(3),(172,1,1))
  if n not in delta:
   p=src.data.bones[n].parent
   delta[n]=get(p.name if p else None)
  return delta[n]
 for n in list(delta):
  parent=src.data.bones[n].parent
  r=S[n][:3,:3];p=get(parent.name if parent else None)
  mat=np.linalg.inv(r)@np.linalg.inv(p)@delta[n]@r
  quats=np.array([Matrix(x).to_quaternion()for x in mat])
  sg=np.where(np.einsum('ij,ij->i',quats[:-1],quats[1:])<0,-1.,1.)
  quats[1:]*=np.cumprod(sg)[:,None]
  channels[n,'rotation_quaternion']=quats
 for n in ('Root','DEF-Shoulder.L','DEF-Shoulder.R'):
  name=mp[n];v=locs[:,names.index(n)]
  channels[name,'location']=v@dest[n][:3,:3].T@np.linalg.inv(S[name][:3,:3]).T
 return channels
def animate(src,channels,mode):
 a=B.actions.new(mode+' / 小刻 · 重定向 F000–171')
 ad=src.animation_data_create();ad.action=a
 slot=a.slots.new('OBJECT',src.name);ad.action_slot=slot
 strip=a.layers.new('PMX motion').strips.new(type='KEYFRAME')
 bag=strip.channelbags.new(slot)
 for (name,key),values in channels.items():
  path=src.pose.bones[name].path_from_id(key)
  for i,v in enumerate(values.T):
   curve=bag.fcurves.new(path,index=i)
   curve.keyframe_points.add(len(v))
   curve.keyframe_points.foreach_set('co',np.array([np.arange(len(v)),v],'f').T.copy().ravel())
   for kf in curve.keyframe_points:kf.interpolation='LINEAR'
   curve.update()
 a['mode537']=mode;a['native_pmx_motion']=False
 return a
def copy(p,src,n,typ='COPY_ROTATION',space='POSE',gain=1.):
 c=p.constraints.new(typ);c.name='537 / '+n;c.target=src;c.subtarget=n;c.target_space=space;c.owner_space=space;c.influence=gain
 return c
def source_rules(src):
 p=src.pose.bones
 for z in '左右':
  for n in ('腕捩','手捩'):
   copy(p[z+n+'1'],src,z+n,'COPY_ROTATION','LOCAL',.5)
  q=copy(p[z+'肩C'],src,z+'肩P','COPY_ROTATION','LOCAL')
  q.invert_x=q.invert_y=q.invert_z=True
  for n in ('足','ひざ','足首'):
   copy(p[z+n+'D'],src,z+n,'COPY_TRANSFORMS')
  # The project supplies joint orientations. IK controls track the FK solution,
  # without a second IK solve or a dependency loop.
  for n,m in [('足ＩＫ','足首'),('つま先ＩＫ','つま先')]:
   copy(p[z+n],src,z+m,'COPY_LOCATION')
  copy(p[z+'目'],src,'両目','COPY_ROTATION','LOCAL')
def bind(arm,src,mp,saved,mode):
 names,poses,locs=saved;ad=arm.animation_data
 if mode=='K1':
  ad.action=None
 else:
  orig=ad.action;idx=ad.action_slot.identifier
  act=orig.copy();act.name=mode+' / 基石 · 衣发控制'
  ad.action=act
  sl=next(q for q in act.slots if q.identifier==idx)
  ad.action_slot=sl
  bag=act.layers[0].strips[0].channelbag(sl)
  paths=tuple(arm.pose.bones[n].path_from_id()+'.' for n in mp)
  for fc in list(bag.fcurves):
   if fc.data_path.startswith(paths):bag.fcurves.remove(fc)
  arm['dedicated_fcurves537']=len(bag.fcurves)
 for b in arm.pose.bones:
  b.matrix_basis=Matrix.Identity(4)
 arm.pose.bones['DEF-Head'].location=Vector(locs[0,names.index('DEF-Head')])
 arm.pose.bones['DEF-Head'].scale=Vector(np.linalg.norm(poses[0,names.index('DEF-Head'),:3,:3],axis=0))
 for n,s in mp.items():
  p=arm.pose.bones[n];copy(p,src,'RT537.'+n)
  if n in ('Root','DEF-Shoulder.L','DEF-Shoulder.R'):copy(p,src,'RT537.'+n,'COPY_LOCATION')
 arm['driver537']=src.name;arm['mode537']=mode
def apply(sc,oo,mode):
 assert mode in ('K1','K2')
 assert C.scene==sc
 arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')
 initial=sc.frame_current;sc.frame_set(0);C.view_layer.update()
 data,sha=pmx_data()
 mp=mapping();corr=calibration(data,arm)
 saved=sample(sc,arm)
 src=create(sc,arm,mode,data,sha,mp,corr)
 source_rules(src)
 motion=basis(arm,src,data,mp,corr,saved)
 animate(src,motion,mode);bind(arm,src,mp,saved,mode)
 src['target537']=arm.name;src['body_map537']=json.dumps(mp,ensure_ascii=False)
 src['source_note537']='PMX 777 + RT537 calibration. U1 test sequence retargeted to original PMX bind. IK handles follow FK. No simulation.'
 sc.frame_set(initial);C.view_layer.update()
 print('PMX',mode,len(src.data.bones),len(mp),arm.get('dedicated_fcurves537',0),flush=True)
 return src
