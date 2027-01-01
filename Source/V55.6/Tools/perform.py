"""HOLD in-place left turn, CMU sit/stand, N1 greeting. Joint orientation is transformed through the existing calibrated rig."""
def animate():
 s.frame_set(354);update()
 Q=Quaternion;Y=Vector((0,1,0));A=src.pose.bones
 U,V,RIG=[dict(np.load(base/'Tools'/(k+'.npz')))for k in ['turn','seat','rig']]
 theta=float(U['yaw'][-1]);offset=U['root'][-1].copy()
 D={k:np.concatenate([U[k],V[k],np.repeat(V[k][-1:],nt-232,axis=0)])for k in set(U)&set(V)}
 def rot(n):return A[n].bone.matrix_local.to_quaternion()
 def local(n,q):return (rot(n).inverted()@q@rot(n)).normalized()
 def idle_d(n):return (A[n].matrix.to_quaternion()@rot(n).inverted()).normalized()
 def old(owner):
  st=owner.animation_data.nla_tracks[-1].strips[0]
  assert st.frame_start==360
  return {(fc.data_path,fc.array_index):fc for fc in st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves}
 prev=old(src)
 fingers=[side+k+j for side in '左右' for k in ('人指','中指','薬指','小指') for j in '１２３']
 names=['下半身','上半身','上半身1','上半身2','首','頭']+[side+n for side in '左右' for n in ('足','ひざ','足首','つま先','肩','腕','腕捩','ひじ','手捩','手首')]+fingers
 idle={n:A[n].rotation_quaternion.copy() for n in names}
 channels={n:[] for n in names}
 def oldquat(n,t):
  key=A[n].path_from_id('rotation_quaternion')
  return Q([prev[key,k].evaluate(t)for k in range(4)]).normalized() if (key,0)in prev else idle[n].copy()
 path=np.zeros((nt,3));yaw=np.zeros((nt,3));rootloc=np.zeros_like(path)
 yaw[:96,2]=U['yaw']-theta
 path[:96]=(U['root']-offset)@np.array(Q(z,-theta).to_matrix()).T
 rootloc[96:232]=V['root']
 # Preserve the seat support in the same local convention as V53.9.
 strip_action(carrier,'P1 · 原地换向 / HOLD',{'location':path,'rotation_euler':yaw})
 pitch=[]; seat=[]
 for i in range(nt):
  dt=idle.copy()
  pel=Matrix(D['pel'][i]).to_quaternion()
  chest=Matrix(D['torso'][i]).to_quaternion()
  head=Matrix(D['head'][i]).to_quaternion()
  thrust=band(5,14,79,94,i); sit=smooth((-rootloc[i,2]-.008)/.308)
  seat.append(sit);att=band(0,12,222,240,i)
  dt['上半身']=local('上半身',pel);dt['下半身']=local('下半身',pel)
  for n,w in [('上半身1',.5),('上半身2',.5)]:dt[n]=local(n,Q().slerp(pel.inverted()@chest,w))
  for n in ['首','頭']:dt[n]=local(n,Q().slerp(chest.inverted()@head,.5))
  pitch.append(np.mean([atan2(-D['thigh'+code][i,1],-D['thigh'+code][i,2])for code in 'LR']))
  for side,code,sg in [('右','R',-1),('左','L',1)]:
   a,b,c,d=map(Vector,RIG['leg'+code]);t0=(b-a).normalized();k0=(c-b).normalized()
   dir1=Vector(D['thigh'+code][i]);dir2=Vector(D['shin'+code][i])
   shoe=Matrix(D['foot'+code][i]).to_quaternion();heading=shoe.to_euler().z
   upper=Q(dir1,-.44*heading)@t0.rotation_difference(dir1)@idle_d(side+'足')
   lower=Q(dir2,-.70*heading)@k0.rotation_difference(dir2)@idle_d(side+'ひざ')
   foot=shoe@idle_d(side+'足首');toe=shoe@idle_d(side+'つま先')
   for n,v in [('足',pel.inverted()@upper),('ひざ',upper.inverted()@lower),('足首',lower.inverted()@foot),('つま先',foot.inverted()@toe)]:
    dt[side+n]=local(side+n,v)
   swing=D['swing'+code][i];flex=D['flex'+code][i]
   bend=chest.to_euler().x if i>=96 else 0.
   wave=band(102,120,203,220,i)
   ab=(.030*smooth(pitch[-1]/.112)*(1.-smooth((pitch[-1]-.24)/.30)) if 96<=i<232 else 0.)+.045*thrust+.070*wave+.07*smooth(bend/.6)
   # Narrow the elbow-to-hand path once the wrists clear the skirt.
   fold=float(V['seat_weight'][i-96]) if 96<=i<232 else 0.
   arm=Q(Y,-sg*(ab+.018*fold))@Q(x,-swing-bend-.022*fold)
   settled=fold**2*smooth((bend+.107)/.122)
   fore=Q(z,-sg*(.24*wave+.725*fold+.047*settled))@Q(x,-flex+(.176+.36*bend)*fold+(.164 if sg==1 else .245)*settled)
   hand=Q(z,-sg*.04*settled)@Q(Y,sg*(.09*wave-.48*fold))@Q(x,.30*flex-.088*fold+.123*settled+.045*fold)
   for n,m in [('肩',Q(z,sg*.02*wave)),('腕',arm),('ひじ',fore),('手首',hand)]:
    dt[side+n]=local(side+n,m)@idle[side+n]
   for n in fingers:
    if n[0]!=side:continue
    bend=.175+.033*'人中薬小'.index(n[1])
    v=lambda name:A[side+name].bone.head_local
    f=v('中指１')-v('手首');palm=(v('人指１')-v('小指１')).cross(f).normalized()*(-sg)
    dt[n]=local(n,Q(f.cross(palm),bend*att*(.56 if n[-1]=='３' else 1.)))@idle[n]
  for n in names:
   if i>=232 and n not in ('下半身','上半身') and n[1:] not in ('足','ひざ','足首','つま先'):dt[n]=dt[n].slerp(oldquat(n,i-152),smooth((i-231)/5))
   channels[n].append(tuple(dt[n].normalized()))
 curves={A[n].path_from_id('rotation_quaternion'):q for n,q in channels.items()}
 curves[A['全ての親'].path_from_id('location')]=rootloc@np.array(rot('全ての親').to_matrix())
 body=strip_action(src,'P1 · 侧身、落座与问好 / HOLD × CMU × N1',curves)
 body['credit']='HOLD, RAI Institute + Boston Dynamics. CMU Graphics Lab, NSF EIA-0196217. Bandai Namco Research Inc., CC BY-NC 4.0.'
 for k in ('0010','0012','0422','0423'):
  keys=obj(k).data.shape_keys;ex=old(keys);curves={}
  for (p,col),fc in ex.items():
   vals=[]
   for i in range(nt):
    blink=sum(band(q,q+2.6,q+3.3,q+7,i)for q in [8,73,118,181,214])
    tx=.255*band(0,6,43,79,i)-.15*band(139,149,169,181,i)
    ty=.24*band(87,102,121,138,i)+.103*band(182,191,205,222,i)
    smile=.081*band(2,19,94,105,i)+.213*band(122,144,178,204,i)+.08*band(207,225,233,242,i)
    v={'Blink':blink,'LidArc':1-abs(2*blink-1),'HappyLid':blink*.22,'LookRight':max(0,tx)*(1-blink),'LookLeft':max(0,-tx)*(1-blink),'LookDown':ty*(1-blink),'Smile':smile,'Joy':smile*.39}.get(p.split('"')[1],0.)
    w=smooth((i-231)/5);vals.append([(1-w)*v+w*fc.evaluate(max(80,i-152))])
   curves[p]=vals
  strip_action(keys,'P1 · 目光先行 / '+k,curves)
 # Reuse measured skirt poses as a continuous function of thigh angle.
 a=ks.animation_data.nla_tracks[0].strips[0]
 fcurves=a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
 fit=np.array([0,.415,.593,.827,1.194,1.384])
 phase=np.interp(np.asarray(pitch),fit,[130,140,145,150,155,160])
 phase[:96]=171;phase[232:]=171
 phase[np.array(pitch)<.012]=171
 cloth={}
 for fc in fcurves:
  key=fc.data_path
  if not ('Drape_' in key or 'clothes_' in key):continue
  if key not in cloth:cloth[key]=np.zeros((nt,4 if 'rotation' in key else 3))
  cloth[key][:,fc.array_index]=[fc.evaluate(t)for t in phase]
 vel=np.gradient(yaw[:,2])*24;acc=np.gradient(vel)*24
 height=np.array(seat)
 for code,sg in [('L',1),('R',-1)]:
  for level,omega in [('U',14),('D',11)]:
   p=ks.pose.bones['V36-Wing-'+level+'.'+code]
   g=p.bone.matrix_local.to_quaternion();y=0.;v=0.;qs=[]
   for j in range(nt):
    target=np.clip(-.035*vel[j]-.003*acc[j],-.098,.098)
    for _ in range(5):
     v+=(omega**2*(target-y)-1.27*omega*v)/120;y+=v/120
    q=Q(z,y)@Q(x,(.39 if level=='D' else .27)*height[j])@Q(Y,-sg*.12*height[j])
    qs.append(tuple((g.inverted()@q@g).normalized()))
   cloth[p.path_from_id('rotation_quaternion')]=qs
 strip_action(ks,'P1 · 屈髋裙褶与羽饰',cloth)
 s.frame_end=last;s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=last
 s.frame_set(first);update()
 print('applied',nt,flush=True)
