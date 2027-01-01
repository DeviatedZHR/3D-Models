"""PMX skirt, reduced order coupled 6 x 3 x 2 bending modes; SI units.
Keeps V38's articulation and topology. Changes are only residual elastic DOFs.
Wind is world velocity in m/s. Inputs from Blender and solver parameters are
resampled when running apply(s, env) from a fresh pre-simulation scene.
"""
from pathlib import Path
import bpy, math, json, numpy as np
from mathutils.bvhtree import BVHTree

PARAM=dict(substeps=8,gravity=9.81,mass_scale=.045,stiffness_scale=.307,air_density=1.21,drag=1.38,
           inertia=.85,normal_skin=.002,max_mm=35.,gravity_settle_sec=3.,link_k=4.9,rim_k=1.05,
           material_width=.19,wind_scale=1.,gain=1.)
def S(u,a=0.,b=1.):
 t=np.clip((u-a)/(b-a),0,1);return t*t*(3-2*t)
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return X@M[:3,:3].T+M[:3,3]
def writekeys(o,geoms,q,F):
 # local deformation fields in metres in the object's rest space before skinning
 sk=o.data.shape_keys
 assert not sk.animation_data.action
 sk.animation_data_create()
 act=bpy.data.actions.new('39 · 裙摆积分 / '+o.name[5:])
 sk.animation_data.action=act
 slot=act.slots.new(id_type='KEY',name=sk.name);sk.animation_data.action_slot=slot
 bag=act.layers.new('39 · 二次位移').strips.new(type='KEYFRAME').channelbags.new(slot)
 I=np.linalg.inv(np.array(o.matrix_world)[:3,:3])
 V=np.empty((len(o.data.vertices),3),'f');sk.key_blocks[0].data.foreach_get('co',V.ravel())
 lines=[]
 for j,D in enumerate(geoms):
  if np.max(abs(D))<.0002:continue
  k=o.shape_key_add(name='39 · 裙摆 %02d.%s.%s'%(j//6+1,1+(j//2)%3,['张合','侧移'][j%2]),from_mix=False)
  k.slider_min=-1.;k.slider_max=1.
  k.data.foreach_set('co',np.asarray(V+D@I.T*.05,dtype='f').ravel())
  fc=bag.fcurves.new(k.path_from_id('value'))
  fc.keyframe_points.add(len(F)+1)
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
  lines.append((j,fc))
 sk.update_tag();o.data.update()
 return lines
def setcurves(lines_list,q,F):
 for lines in lines_list:
  for j,fc in lines:
   data=np.c_[np.r_[F[0]-1,F],np.r_[0.,q[:,j]/.05]]
   fc.keyframe_points.foreach_set('co',data.astype('f').ravel());fc.update()
 bpy.context.view_layer.update()

def apply(s,env):
 cfg=dict(PARAM);cfg.update(env.get('skirt',{}))
 source=json.loads(next(t.as_string()for t in bpy.data.texts if t.name.startswith('31W')and '物理' in t.name))
 PM=source['original']
 weights={r[0]:r[2:4] for r in map(json.loads,bpy.data.texts[source['weights_text']].as_string().splitlines())}
 rb={x['id']:x for x in PM['rigid']};bones={x['id']:x for x in PM['bones']}
 J=[x for x in PM['joints']if 'スカート' in x['name']]
 chains=[]
 for j in J:
  if j['body_A']!=2:continue
  chain=[j]
  while True:
   nxt=[x for x in J if x['body_A']==chain[-1]['body_B']]
   if not nxt:break
   chain+=nxt
  chains.append(chain)
 assert len(chains)==6 and all(len(c)==3 for c in chains)
 joints=sum(chains,[]);rigid=[rb[x['body_B']] for x in joints]
 ids=[x['bone'] for x in rigid];F=list(range(int(env['start']),int(env['end'])+1))
 fps=env['fps'];dt=1./fps
 def sel(n):return next(o for o in s.objects if o.name.startswith(n))
 G=[sel('31 · '+n)for n in ['挂颈内裙','侧裙','钴蓝','下摆']]
 bodies=[sel('双腿'),sel('35 · 安全')]
 O=s.objects['RIG_FEMEND'];B=O.pose.bones
 s.frame_set(1);at_rest=[P(o)for o in G];base=at_rest[0]
 # Fit PMX waist to V38 current torso and hem. PMX Y is vertical.
 tips=np.array([bones[i]['tail_offset'] for i in ids]);pos=np.array([j['position']for j in joints])
 ref=np.array([(B['Thigh.L'].head+B['Thigh.R'].head)*.5])[0]
 top=ref[2]+.133;bottom=np.percentile(base[:,2],.7)
 h=(top-bottom)/(pos[0,1]-np.mean((pos+tips)[2::3,1]))
 lengths=np.linalg.norm(tips,axis=1)*h
 radial=pos[::3,[0,2]]-np.mean(pos[::3,[0,2]],axis=0)
 radial/=np.linalg.norm(radial,axis=1,keepdims=True)
 theta=np.arctan2(radial[:,1],radial[:,0])
 ring=np.argsort(theta);near=np.argsort(ring)
 # atan2 on an elliptical cross section. The same interpolation field spans all layers.
 zc=top-(pos[0,1]-(pos[:,1]+tips[:,1]*.89))*h
 r=np.repeat(radial,3,axis=0);z=np.zeros(18)
 slope=np.linalg.norm(tips[:,[0,2]],axis=1)/np.maximum(-tips[:,1],.1)
 modes=np.stack((np.c_[r,slope]/np.sqrt(1+slope[:,None]**2),np.c_[-r[:,1],r[:,0],z]),axis=1)
 def bases(X):
  x,y,z=X.T;phi=np.arctan2((y+.006)*1.21,x)
  W=np.exp((np.cos(phi[:,None]-theta[None,:])-1)*4.75)
  W/=np.maximum(W.sum(axis=1,keepdims=True),1.e-8)
  vertical=np.exp(-.5*((z[:,None]-zc[None,:])/(h*.55))**2).reshape((-1,6,3))
  vertical/=np.maximum(vertical.sum(axis=2,keepdims=True),1.e-9)
  return (W[:,:,None]*vertical).reshape(-1,18),S(z,top-.023,bottom+.008)**1.45
 # The first material shell is the moving support. Use a weighted patch around each guide.
 geom=[];first=G[0]
 attr=first.data.attributes.get('PMX31_source_id')
 src=np.zeros((len(base),18))
 if attr:
  for i,idx in enumerate(attr.data):
   for bone,w in zip(*weights[idx.value]):
    if bone in ids:src[i,ids.index(bone)]+=w
 for X in at_rest:
  W,active=bases(X)
  geom.append((W[:,:,None,None]*modes[None,:,:,:]*active[:,None,None,None]).reshape(-1,36,3).swapaxes(0,1))
 W,active=bases(base);guide=W**2*(.33+src*2.)*active[:,None]
 guide=guide.T/np.maximum(guide.sum(axis=0)[:,None],1.e-8)
 assert guide.sum(axis=1).min()>.999
 if env.get('cached',False):
  # Integration cache is for the exact same V38 articulation pass and V39 test motion.
  # Disable when modifying controls, motion, garment geometry or solver constants.
  cache=Path(__file__).with_name('cache.json')
  info=json.loads(cache.read_text('utf8'))
  assert info['pmx']==PM['sha256'] and info['PARAM']==cfg
  assert info['summary']['fps']==fps and info['summary']['pieces']==[o.name for o in G]
  assert [r['frame'] for r in info['trajectory']]==F
  assert np.max(np.abs(np.array([r['wind'] for r in info['trajectory']])-np.array([env['wind'](t) for t in F]))) <1.e-7
  Q=np.array([r['q_mm'] for r in info['trajectory']]).reshape(len(F),36)*.001
  lines=[writekeys(o,g,Q,F)for o,g in zip(G,geom)]
  setcurves(lines,Q,F)
  text=bpy.data.texts.get('39 · 裙摆物理参数.json') or bpy.data.texts.new('39 · 裙摆物理参数.json')
  text.clear();text.write(json.dumps({k:n for k,n in info.items()if k!='trajectory'},ensure_ascii=False,indent=1,default=float))
  s.frame_set(F[0]);return dict(**info['summary'],integration_cache='cache.json')
 Mref=np.linalg.inv(np.array(O.matrix_world@B['DEF-Spine'].matrix)[:3,:3])
 centers=[];rot=[];legs=[];sit=[]
 for t in F:
  s.frame_set(t)
  centers.append(guide@P(first))
  rot.append(np.array(O.matrix_world@B['DEF-Spine'].matrix)[:3,:3]@Mref)
  legs.append([[tuple(B['Thigh.'+a].head),tuple(B['Thigh.'+a].tail)]for a in 'LR'])
  sit.append(float(S(-B['TORSO-Spine'].location.y,.022,.285)))
  if t%100==0:print('SK-anchors',t,flush=True)
 centers=np.array(centers);rot=np.array(rot);legs=np.array(legs)
 # Damped elastic links driven by acceleration of the V38 kinematic shell.
 sm=centers
 for _ in range(2):
  ex=np.pad(sm,((1,1),(0,0),(0,0)),mode='edge');sm=.25*(ex[:-2]+ex[2:])+.5*sm
 vel=np.gradient(sm,dt,axis=0);acc=np.gradient(vel,dt,axis=0)
 amax=np.linalg.norm(acc,axis=2,keepdims=True)
 acc*=np.minimum(1.,10./np.maximum(amax,1.e-6))
 span=np.array([b['size'][0]*h for b in rigid])
 legR=np.mean([rb[i]['size'][0] for i in (4,6)])*h
 layer=np.tile(np.arange(3),6);sk=np.repeat(np.array([1.07,1.07,.97,.97,1.025,1.025]),3)
 mass=np.array([b['mass'] for b in rigid])*cfg['mass_scale']*np.array([1.,.88,.74])[layer]*sk
 spring=np.array([np.mean(j['rotation_spring']) for j in joints])*cfg['stiffness_scale']*np.array([2.15,1.2,.81])[layer]*sk**1.7
 damp=np.array([.5*(b['linear_damping']+b['angular_damping']) for b in rigid])*np.array([.94,.77,.653])[layer]
 limits=np.array([j['rotation_max'][0]for j in joints])*lengths*.68
 inertia=cfg['inertia']*np.array([.56,.88,1.])[layer]
 area=lengths*cfg['material_width']
 # Laplacian from PMX body A/B graph (serial) and angular neighbors (hoop constraint).
 L=np.zeros((18,18))
 for i in range(18):
  for j,k in ([(i-1,cfg['link_k'])]if layer[i]else[])+[(ring[(near[i//3]+1)%6]*3+layer[i],cfg['rim_k'])]:
   L[i,i]+=k;L[j,j]+=k;L[i,j]-=k;L[j,i]-=k
 visc=2*np.sqrt(mass*spring)*damp
 invm=1./mass
 kx=-spring[:,None]/mass[:,None]*np.array([1.,.86])
 sub=cfg['substeps'];step=dt/sub
 world=np.array([0.,0.,-cfg['gravity']]);grav=np.sum(modes*world[None,None,:],axis=2)
 q=np.zeros((18,2));u=q.copy()
 def advance(force,F,lim,depth):
  nonlocal q,u
  drag=visc*invm*(1+depth*.74)
  v3=np.sum(q[:,:,None]*modes,axis=1)
  link=-np.sum((L@v3)[:,None,:]*modes,axis=2)*invm[:,None]
  u+=step*(kx*q+force+link-drag[:,None]*u)
  q+=step*u
  r=np.linalg.norm(q,axis=1);cl=np.maximum(r/limits,1.)
  q/=cl[:,None];u/=cl[:,None]
  if lim is not None:
   mask=(q[:,0]<lim)
   q[:,0]=np.maximum(q[:,0],lim);u[mask,0]=np.maximum(u[mask,0],0.)
   return int(mask.sum())
 pre=[]
 for k in range(round(cfg['gravity_settle_sec']/dt)):
  for _ in range(sub):advance(grav,0,None,0.)
  pre.append([float(np.max(np.abs(q)))*1000,float(np.max(np.abs(u)))*1000])
 eq=q.copy();u[:]=0.
 # Calibrated reference is the gravity-settled V38 A pose. q-eq is the elastic residual.
 trajectory=[];steps=[];vold=None
 for i,t in enumerate(F):
  R=rot[i];P0=centers[i];a,b=legs[i,:,0],legs[i,:,1];e=b-a
  frac=np.clip(np.sum((P0[:,None]-a)*e,axis=2)/np.sum(e*e,axis=1)[None,:],0,1)
  dist=np.linalg.norm(P0[:,None]-(a+frac[:,:,None]*e),axis=2).min(axis=1)
  clearance=np.maximum(0.,dist-legR-.9*span-cfg['normal_skin'])
  lim=eq[:,0]-np.minimum(clearance,.011)
  # Aerodynamic drag and inertia in the torso frame, local relative velocity.
  air=(np.array(env['wind'](t))*cfg['wind_scale']-vel[i])@R
  pressure=(.5*cfg['air_density']*cfg['drag']*area*invm)[:,None]*np.linalg.norm(air,axis=1)[:,None]*air
  pressure*=.48+.52*np.abs(np.sum(air[:,:2]*r,axis=1)/np.maximum(.01,np.linalg.norm(air,axis=1)))[:,None]
  f=world@R-(acc[i]@R)*inertia[:,None]+pressure
  force=np.sum(modes*f[:,None],axis=2)
  if vold is None:vold=force
  hits=0
  for it in range(sub):
   hits+=advance(vold+(force-vold)*((it+1)/sub),t,lim,sit[i])
  vold=force
  # The lap gets a second kinematic contact as it approaches the seat.
  coeff=np.maximum(.025,1.-.975*sit[i])
  w=(q-eq)*coeff*cfg['gain']
  w*=np.minimum(1.,cfg['max_mm']*.001/np.maximum(np.linalg.norm(w,axis=1),1e-7))[:,None]
  trajectory.append(w.reshape(-1));steps.append(dict(frame=t,contact_substeps=hits,lap_lock=sit[i],wind=list(env['wind'](t))))
 raw=np.array(trajectory);Q=raw.copy()
 print('SK raw',np.max(abs(Q))*1000,flush=True)
 s.frame_set(1)
 lines=[writekeys(o,g,Q,F)for o,g in zip(G,geom)]
 setcurves(lines,Q,F)
 # Mesh-level guard. Backtrack elastic displacements only if the skinned output hits skin or the safety layer.
 def polys(o):
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  return [tuple(x.vertices)for x in e.data.loop_triangles]
 triangles={o:polys(o)for o in G+bodies}
 def tree(o):return BVHTree.FromPolygons(P(o).tolist(),triangles[o],all_triangles=True)
 def check(index):
  bad={}
  for i in index:
   if F[i]%100==0:print('SK-guard',F[i],flush=True)
   s.frame_set(F[i]);skin=[tree(o)for o in bodies]
   for j,o in enumerate(G):
    t=tree(o)
    for k,c in enumerate(skin):
     n=len(t.overlap(c))
     if n:bad.setdefault(i,{})[str(j)+'-'+str(k)]=n
  return bad
 passes=[];gain=np.ones(len(F));bad=check(range(len(F)))
 if bad:print('SK collisions',len(bad),[(F[i],n)for i,n in bad.items()][:12],flush=True)
 for trial in range(7):
  if not bad:break
  passes.append({F[i]:m for i,m in bad.items()})
  last=gain.copy()
  for i in bad:
   limit=(last[i]*.52 if trial<5 else 0.)
   gain=np.minimum(gain,limit+(1-limit)*S(abs(np.arange(len(F))-i),0.,4.))
  Q=raw*gain[:,None]
  setcurves(lines,Q,F)
  bad=check(np.where(abs(last-gain)>1e-7)[0])
  if bad:print('SK pass',trial,len(bad),flush=True)
 # Actual same-frame displacement of PMX inner-shell sampled from the final control coefficients.
 world_offsets=(Q@geom[0].reshape(36,-1)).reshape(len(F),-1,3)
 dist=np.linalg.norm(world_offsets,axis=2)*1000.
 for i,row in enumerate(steps):
  row.update(gain=float(gain[i]),inner_shell_max_restspace_mm=float(dist[i].max()),q_mm=(Q[i].reshape(6,3,2)*1000.).round(9).tolist())
 summary=dict(pieces=[x.name for x in G],chains=[[j['name']for j in c]for c in chains],pmx_weights_nonzero=int(np.count_nonzero(src.sum(axis=1))),m_per_pmx_unit=h,rest_z_m=[top,bottom],frames=[F[0],F[-1]],fps=fps,curves=[len(g)for g in lines],mesh_guard_frames=int((gain<1).sum()),residual={F[i]:j for i,j in bad.items()},max_restspace_mm=float(dist.max()),first_mm=float(dist[0].max()),last_mm=float(dist[-1].max()))
 notes=dict(summary=summary,pmx=PM['sha256'],PARAM=cfg,PMX_bones=ids,PMX_rigid=[b['id']for b in rigid],PMX_joints=[j['id']for j in joints],node_lengths_m=lengths.tolist(),kc_N_per_m=spring.tolist(),masses_kg=mass.tolist(),damping_ratios=damp.tolist(),accel_follow=inertia.tolist(),area_m2=area.tolist(),limit_m=limits.tolist(),settling_max_mm_velocity_mm_s=pre,mesh_clamp_passes=passes,trajectory=steps)
 path=Path(env.get('skirt_log',Path(__file__).with_name('cache.json')))
 path.write_text(json.dumps(notes,ensure_ascii=False,default=float),'utf8')
 text=bpy.data.texts.get('39 · 裙摆物理参数.json') or bpy.data.texts.new('39 · 裙摆物理参数.json')
 text.clear();text.write(json.dumps({k:n for k,n in notes.items()if k!='trajectory'},ensure_ascii=False,indent=1,default=float))
 s.frame_set(F[0]);return summary

