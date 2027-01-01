"""Waist fans, six-DOF mount → four independently damped 3-axis elastic hinges.
All distances SI. Re-bake from V39 base, before the wing curves exist.
Rest geometry represents a supported 1g pose. The rest spring pre-load counters
the static upright gravitational moment. Gravity remains in the world frame.
"""
import math,json,time
from pathlib import Path
import numpy as np
from mathutils import Quaternion
import bpy
PTH=Path(__file__).resolve().parent
NAMES=['V36-Wing-'+n for n in ['U.L','D.L','U.R','D.R']]
# mass kg, angular stiffness N m/rad, damping ratio, added inertia factor,
# gravity gain, drag area x Cd in m², max extension angle deg, proxy pad mm
PROPS=[
 [.023, .327, .51,.77,.88,.023,11,4],
 [.019, .189, .55,.88,.96,.014,10,4],
 [.024, .281, .49,.81,.88,.022,11,4],
 [.020, .160, .53,.93,.96,.015,10,4]]
def pts(obj,dg):
 e=obj.evaluated_get(dg);v=e.data.vertices
 x=np.empty((len(v),3),'f');v.foreach_get('co',x.ravel())
 M=np.array(e.matrix_world)
 return x@M[:3,:3].T+M[:3,3]
def reduce_mesh(x,d=.021):
 # Include the detached secondary feathers in the same rigid proxies.
 ids=np.unique(np.round(x/d).astype('i'),axis=0,return_index=True)[1]
 return x[ids]
def acquire(s,env):
 r=s.objects['RIG_FEMEND'];B=r.pose.bones
 s.frame_set(env['start']);dg=bpy.context.evaluated_depsgraph_get()
 wings=[B[n] for n in NAMES];W=np.array(r.matrix_world)
 parented=[o for o in s.objects if o.parent==r and o.parent_bone in NAMES]
 R0=np.array([np.array(r.matrix_world@b.matrix) for b in wings])
 parts=[];tips=[];com=[]
 for j,n in enumerate(NAMES):
  chunks=[]
  for o in parented:
   if o.parent_bone!=n or o.type!='MESH':continue
   x=(pts(o,dg)-R0[j,:3,3])@R0[j,:3,:3]
   if o.name.startswith('光羽'):
    tips.append(x[np.linalg.norm(x,axis=1).argmax()]);com.append(x.mean(axis=0)*1.025)
   chunks.append(x)
  x=np.vstack(chunks);x=x[np.linalg.norm(x,axis=1)>.052];parts.append(reduce_mesh(x))
 # Pose-following sleeve, arm, skirt and thigh proxies. Broad phase uses
 # bone-local capsules, not screenshots, with a separate padded cushion box.
 stool=next((o for o in s.objects if o.name.startswith('38 · 座垫')),None)
 def bone(n): 
  b=B[n]
  return [W[:3,:3]@np.array(pos)+W[:3,3]for pos in (b.head,b.tail)]
 Rs=[];caps=[]
 for f in range(env['start'],env['end']+1):
  s.frame_set(f);rs=np.array([np.array(r.matrix_world@b.matrix) for b in wings]);Rs.append(rs)
  wh=[]
  for side in ['L','R']:
   ua,el=bone('UpperArm.'+side);fore,wr=bone('Forearm.'+side);hi,knee=bone('Thigh.'+side)
   wh.extend([[ua,el,[.075,.075,0]],[fore,wr,[.075,.084,0]],[hi,knee,[.096,.073,0]]])
  hi,lo=bone('DEF-Spine')
  wh.append([lo,hi,[.104,.130,0]])
  caps.append(wh)
 return dict(anchors=np.array(Rs),capsules=np.array(caps),com=np.array(com),tips=np.array(tips),parts=parts,stool=(None if stool is None else [np.array(stool.matrix_world.translation),.5*np.array(stool.dimensions)]),objects=len(parented))
def matrix(u):
 a=np.linalg.norm(u,axis=1);r=np.eye(3)[None,:,:]
 w=np.zeros((4,3,3));w[:,0,1]=-u[:,2];w[:,0,2]=u[:,1];w[:,1,2]=-u[:,0];w-=w.transpose(0,2,1).copy()
 return r+np.sinc(a[:,None,None]/np.pi)*w+.5*np.square(np.sinc(a[:,None,None]/(2*np.pi)))*(w@w)
def mul(M,v):return (M@v[...,None])[...,0]
def project(A,caps,parts,stool,theta,vel,pad,log):
 # Visual proxy radius is relative to an articulated centreline, m. A distance
 # inequality acts through torque at the root, not a free tip translation.
 mat=matrix(theta);ma=0
 for j,x in enumerate(parts):
  r=A[j,:3,:3];u=A[j,:3,3];p=x@mat[j].T@r.T+u
  cc=caps[[0,1,2,6]if j<2 else [3,4,5,6]]
  a=cc[:,0];d=cc[:,1]-a;t=np.clip(((p[:,None,:]-a)*d).sum(axis=2)/(d*d).sum(axis=1),0,1)
  delta=p[:,None,:]-a-t[:,:,None]*d
  dist=np.sqrt((delta*delta).sum(axis=2))
  inc=cc[:,2,0]+t*(cc[:,2,1]-cc[:,2,0])+pad[j]-dist
  ix,ic=np.unravel_index(inc.argmax(),inc.shape)
  depth=inc[ix,ic];n=delta[ix,ic]/max(dist[ix,ic],1e-6);label=['upper','cuff','thigh','waist'][ic]
  if stool is not None:
   off=p-stool[0];q=np.abs(off)-stool[1];D=pad[j]-np.max(q,axis=1);k=D.argmax()
   if D[k]>depth:
    ix=k;label='seat';depth=D[k];ax=np.argmax(q[k]);n=np.eye(3)[ax]*np.sign(off[ix,ax])
  if depth<=0:continue
  grad=np.cross(mat[j]@x[ix],r.T@n);l=np.linalg.norm(grad)
  if l<1e-5:continue
  lift=min(.039,float(depth/l));theta[j]+=grad*(lift/l)
  vel[j]-=grad*(min(0,float(grad@vel[j]))/(l*l))
  log.append((NAMES[j],label,round(depth*1000,4)));ma=max(ma,lift)
 return ma

def simulate(data,env,properties=PROPS,still=False):
 fps=env['fps'];start=env['start'];M=data['anchors'];T=len(M);R=M[:,:,:3,:3];AT=R.transpose((0,1,3,2));a=M[:,:,:3,3]
 c=data['com'];tips=data['tips'];mass,k,zeta,kacc,gain,area,lim,pad=np.array(properties).T
 J=mass*(1.22*(c*c).sum(axis=1)+.001)
 b=2*zeta*np.sqrt(k*J);alpha=np.radians(lim);pad=pad*.001
 gram=mass[:,None]*gain[:,None]*np.array([0,0,-9.81])
 preload=np.cross(c,mul(AT[0],gram))
 q=a+mul(R,c);V=np.gradient(q,axis=0)*fps;Ac=np.gradient(V,axis=0)*fps
 v=np.zeros((4,3));th=v.copy();U=[];events={};ampl=[];steps=6;dt=1./(fps*steps)
 cap=data['capsules'];parts=data['parts'];seat=data['stool']
 for i in range(T):
  contacts=[];j=max(i-1,0)
  if i>0:
   for h in range(steps):
    t=(h+.5)/steps
    wind=0 if still else np.array(env['wind'](start+j+t))
    rot=matrix(th);arm=mul(rot,c)
    rel=mul(AT[i],wind-((1-t)*V[j]+t*V[i]))-np.cross(v,arm)
    # air force on the cantilever cross section, with edge-on transmission
    drag=.5*1.205*area[:,None]*np.sqrt((rel*rel).sum(axis=1,keepdims=True))*rel
    apparent=mul(AT[i],gram-mass[:,None]*kacc[:,None]*((1-t)*Ac[j]+t*Ac[i]))
    tau=np.cross(arm,apparent+drag)-preload
    soft=np.maximum(0,np.linalg.norm(th,axis=1)/alpha-.69)/.31
    v+=dt*(tau-k[:,None]*(1+2*soft[:,None]**2)*th-b[:,None]*v)/J[:,None]
    th+=dt*v
   for _ in range(3):
    if project(M[i],cap[i],parts,seat,th,v,pad,contacts)<.0001:break
   for x in range(4):
    l=np.linalg.norm(th[x])
    if l>alpha[x]:
     u=th[x]/l;th[x]=u*alpha[x];v[x]-=u*max(u@v[x],0)
  U.append(th.copy());ampl.append(mul(R[i],mul(matrix(th),tips)-tips)*1000)
  if contacts:events[start+i]=contacts
 return np.array(U),np.array(ampl),events
def bake(s,env,angles):
 start=env['start'];r=s.objects['RIG_FEMEND'];B=r.pose.bones
 for j,n in enumerate(NAMES):
  bone=B[n];assert bone.rotation_mode=='QUATERNION'
  for i,u in enumerate(angles[:,j]):
   a=np.linalg.norm(u)
   bone.rotation_quaternion=Quaternion((1,0,0,0)) if a<1.e-8 else Quaternion(tuple(u/a),a)
   bone.keyframe_insert(data_path='rotation_quaternion',frame=start+i,group=n)
 for l in r.animation_data.action.layers:
  for strip in l.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     if 'V36-Wing-' in fc.data_path:
      for kf in fc.keyframe_points:
       if kf.co.x>=start:kf.interpolation='LINEAR'
 s.frame_set(start)
def apply(s,env):
 t0=time.perf_counter()
 if env.get("cached"):
  cache=json.loads((PTH/'wing_diagnostics.json').read_text('utf8'))
  assert cache['start']==env['start'] and cache['fps']==env['fps'] and len(cache['angles_local_rad'])==env['end']-env['start']+1
  assert env.get('wing',PROPS)==cache['props']
  if 'wind_mps' in cache:
   assert np.allclose([env['wind'](f)for f in range(env['start'],env['end']+1)],cache['wind_mps'],atol=1e-6),'Changed wind; re-simulate with cached=False.'
  s.frame_set(env['start'])
  bake(s,env,np.array(cache['angles_local_rad']))
  print('WING CACHED',round(time.perf_counter()-t0,3),flush=True)
  return cache['summary']
 D=acquire(s,env);t1=time.perf_counter()
 print('WING READ',round(t1-t0,2),[len(x)for x in D['parts']],flush=True)
 props=env.get('wing',PROPS);u,d,coll=simulate(D,env,props)
 print('WING RUN',round(time.perf_counter()-t1,2),len(coll),flush=True)
 bake(s,env,u)
 mag=np.linalg.norm(d,axis=2);summary=dict(root_bones=NAMES,num_attached=D['objects'],peak_mm=mag.max(axis=0).round(3).tolist(),peak_deg=np.degrees(np.linalg.norm(u,axis=2).max(axis=0)).round(4).tolist(),end_mm=mag[-1].round(5).tolist(),num_contact_frames=len(coll))
 data=dict(summary=summary,columns='kg,Nm/rad,zeta,inertial_gain,gravity_gain,CdA_m2,limit_deg,pad_mm',props=props,start=env['start'],fps=env['fps'],tip_relative_mm=d.round(5).tolist(),angles_local_rad=u.round(10).tolist(),contact_projections=coll)
 data['wind_mps']=[env['wind'](f) for f in range(env['start'],env['end']+1)]
 out=PTH
 (out/'wing_diagnostics.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
 print('WING DONE',summary,flush=True);return summary

