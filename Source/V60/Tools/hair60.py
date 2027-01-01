"""Head-relative, damped secondary motion on U1's ten existing weighted chains.
No change to bind pose, hair mesh, crown bones, material or original clips.
"""
def install_hair60():
 import hashlib,json,math,numpy as np
 from mathutils import Euler,Quaternion,Vector
 folder=base.parent/'V59/Audit'
 prev=json.loads((folder/'build-U1.json').read_bytes())
 scan=json.loads((folder/'scan-U1.json').read_bytes())
 frames=list(map(int,scan));n=len(frames)
 assert frames==list(range(first,first+n)) and n==len(prev['notes'])==528
 # The U1 head layer is already composed in chest-neutral space. Its yaw
 # still lacks the walking carrier, so apply the latter just once.
 rows=np.deg2rad(np.array([r['head_deg'] for r in prev['notes']]))
 rows[:,0]+=np.array(prev['yaw'])
 R=np.array([np.array(Euler((p,r,y),'XYZ').to_matrix()) for y,p,r in rows])
 focus=np.array([r['focus'] for r in scan.values()])
 origin=focus-R@np.array([0.,-.072,1.515])
 def grad(v):return 24.*np.gradient(v,axis=0)
 def blur(v):
  b=np.pad(v,((1,1),(0,0)),mode='edge')
  return (b[:-2]+2*b[1:-1]+b[2:])*.25
 def local(v):return np.einsum('nji,nj->ni',R,v)
 down=local(np.broadcast_to([0.,0.,-9.81],(n,3)))
 ad=ks.animation_data
 assert not ad.action
 curves={};summary={}
 hair=[b for b in ks.pose.bones if b.name.startswith('Hair_')]
 roots=[b for b in hair if b.name.endswith('_1')]
 assert len(roots)==10 and len(hair)==30
 # Each link reacts to acceleration at its own end, including head rotation.
 # Different layers use related damping times instead of invented oscillations.
 for rootbone in roots:
  group=rootbone.name[:-2];fringe='Fringe' in group;side='Temple' in group;layer=int(group[-1])
  kind='fringe' if fringe else 'temple' if side else 'rear'
  rad=math.radians
  w0={'fringe':24.,'temple':18.2,'rear':16.4}[kind]*(1.-.085*layer)
  zeta={'fringe':.76,'temple':.66,'rear':.63}[kind]
  last=np.zeros((n,3))
  for j in (2,3):
   bone=ks.pose.bones[group+'_'+str(j)]
   assert not bone.constraints and bone.rotation_mode=='QUATERNION'
   B=bone.bone.matrix_local.to_quaternion()
   a=np.array(bone.bone.head_local);b=np.array(bone.bone.tail_local)
   v0=b-a;v0/=np.linalg.norm(v0)
   world=origin+R@b
   speed=blur(grad(world))
   force=local(-blur(grad(speed))-.62*speed)+.43*down
   force-=np.outer(force@v0,v0)
   # Ease inward pressure next to the cheek. Keep a common component on
   # the same side so the painted tips and the small side curls move together.
   normal=np.array([a[0],a[1]-.008,0.]);normal/=max(1.e-6,np.linalg.norm(normal))
   force-=np.outer(np.minimum(0.,force@normal),normal)*(.67 if side else .4)
   tilt=np.cross(v0,force)
   cap=rad((.59 if j==2 else .38) if fringe else ((2.04 if j==2 else 2.55) if side else (2.48 if j==2 else 2.98)))
   omega=w0*(.80 if j==3 else 1.)
   # Tangential acceleration drives small-angle pendula; bound the force
   # before integration and limit the solution radially after integration.
   goal=tilt*(cap/2.86)
   L=np.linalg.norm(goal,axis=1,keepdims=True)
   goal*=1./np.sqrt(1.+(L/(cap*1.75))**2)
   if j==3:goal=.74*goal+.48*last
   curr=goal[0].copy();vel=np.zeros(3);out=np.zeros_like(goal)
   dt=1./(24*6)
   for t,g in enumerate(goal):
    prevg=goal[max(0,t-1)]
    for u in range(1,7):
     target=prevg+(u/6.)*(g-prevg)
     vel+=dt*(omega**2*(target-curr)-2*zeta*omega*vel)
     curr+=dt*vel
    l=np.linalg.norm(curr)
    out[t]=curr*(math.tanh(l/cap)*cap/max(1.e-12,l))
   last=out
   # Stable endpoint of the NLA strip, with no residual rotations on legacy actions.
   qt=[tuple((B.inverted()@Quaternion(Vector(v),float(np.linalg.norm(v)))@B).normalized()) if np.linalg.norm(v)>1.e-9 else (1.,0.,0.,0.)for v in out]
   curves[bone.path_from_id('rotation_quaternion')]=qt
   p=np.rad2deg(np.linalg.norm(out,axis=1))
   summary[bone.name]={'peak_deg':round(float(p.max()),5),'peak_frame':int(frames[p.argmax()]),'rms_deg':round(float(np.sqrt(np.mean(p*p))),5),'omega':omega,'zeta':zeta,'limit_deg':math.degrees(cap)}
 for t in ad.nla_tracks:
  for st in t.strips:
   if st.frame_start<=frames[-1] and st.frame_end>=first and st.action.layers:
    assert not any(fc.data_path in curves for fc in st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves)
 act=strip_action(ks,'V60 · 发梢 / 头部局部惯性',curves,first)
 return dict(action=act.name,method='Damped angular chains in head space, 6 substeps, local acceleration, drag and gravity',n=n,start=first,end=frames[-1],fixed_root_count=len(roots),links=summary,source_sha256=prev['sha256'],scan_sha256=hashlib.sha256((folder/'scan-U1.json').read_bytes()).hexdigest())
