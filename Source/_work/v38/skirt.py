import bpy, numpy as np,math,json
from pathlib import Path
def S(x,a=0.,b=1.):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def apply(s):
 O=s.objects;rig=O['RIG_FEMEND'];B=rig.pose.bones
 def sel(n):return next(o for o in O if o.name.startswith(n))
 g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]
 s.frame_set(1)
 def P(o):
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(ev.data.vertices),3),'f')
  ev.data.vertices.foreach_get('co',X.ravel());M=np.array(ev.matrix_world);return 1000*(X@M[:3,:3].T+M[:3,3])
 def pts(q):
  x=np.empty((len(q.data),3),'f');q.data.foreach_get('co',x.ravel());return x.astype(float)
 def put(o,k,x):k.data.foreach_set('co',np.ascontiguousarray(x,'f').ravel());o.data.update()
 def update():bpy.context.view_layer.update()
 zero={o:P(o)for o in g}
 poses=[921,923,925,927,929,931,933,935,938,941]
 av=[];deltas={o:[]for o in g}
 for o in g:
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
 keys={o:o.shape_key_add(name='38 · 髋屈 01',from_mix=False)for o in g}
 basis={o:pts(k) for o,k in keys.items()}
 for t in poses:
  s.frame_set(t);update()
  hip=np.array(B['Thigh.L'].head)*1000;hip[0]=0
  u=-float(B['TORSO-Spine'].location.y);av.append(u)
  th=math.atan2(-B['Thigh.L'].vector.y,-B['Thigh.L'].vector.z)
  current={o:P(o)for o in g}
  # Invert the evaluated armature map. Apply a common, layer-aware deformation in hip space.
  J={}
  for o,k in keys.items():k.value=1
  for j in range(3):
   for o,k in keys.items():put(o,k,basis[o]+np.eye(3)[j]*.002)
   update()
   for o in g:J.setdefault(o,[]).append((P(o)-current[o])*.5)
  for o,k in keys.items():k.value=0;put(o,k,basis[o])
  for i,o in enumerate(g):
   x,y,z=zero[o].T;z0=z-895;Y=y+8.5
   radius=np.sqrt((x*.76)**2+Y**2)
   front=np.clip(-Y/np.maximum(radius,1.),-1,1)
   a=S(front,-.42,.72)
   h=S(z,1060,895)
   hem=np.clip((1040-z)/275.,0,1.1)
   # On the anterior panel the hem rolls over the thighs, while the lateral panel falls outside the knee.
   f=S(th,.07,1.585)
   x2=x*(1+.094*f*S(z,1060,840))
   b=S(th,.075,1.22)
   y2=Y-b*a*(166*hem+15*h)
   y2+=b*12*S(front,-.2,-.90)*h
   F=S(front,-.18,.61)
   grad=1-math.cos(th)
   z2=z0+F*((138-z0)*grad-44*grad*hem+(radius-145)*.58*grad)*S(z,1040,924)
   z2+=F*32*math.sin(2*th)*S(z,1052,823)
   z2-=S(u,.18,.34)*S(z,882,760)*12*F
   z2+=S(u,.23,.332)*np.maximum(0.,148-radius)*.54*F*S(z,963,827)
   # Drape the centre toward the outside of the knee and let the two side returns hang freely.
   lip=S(abs(x),131,87)*F*S(z,903,772)
   y2-=lip*(46+np.clip(Y+144,-10,55)*.70)*S(u,.13,.327)
   z2-=lip*S(u,.19,.335)*(S(-y2,299,376)*36+S(abs(x),63,16)*40)
   z2+=S(abs(x),26,53)*S(abs(x),124,105)*lip*S(u,.18,.32)*6
   z2-=S(abs(x),128,194)*F*(132*f+34)*S(z,1005,814)
   z2+=12*f*(1-F)*S(z,984,825)
   # Seat contact envelope, no jitter displacement. Turn the softer hem outward along the support plane.
   over=np.maximum(0,(-92-z2))
   z2=z2+S(u,.25,.332)*over*.88
   y2+=S(u,.25,.332)*over*.70*S(front,.3,-.9)
   x2+=np.sign(x)*S(u,.25,.332)*over*.46*(1-a)
   ideal=np.c_[x2,y2,z2]+hip
   w=S(z,1078,978)*S(th,.063,.52)
   target=(ideal-current[o])*w[:,None]
   jac=np.stack(J[o],axis=2)
   delta=np.linalg.solve(jac,target[:,:,None])[:,:,0]*.001
   deltas[o].append(delta)
  print('Drape',t,round(u,5),round(math.degrees(th),1),flush=True)
 s.frame_set(1)
 for o in g:
  for i,ctr in enumerate(av):
   k=keys[o] if i==0 else o.shape_key_add(name='38 · 髋屈 %02d'%(i+1),from_mix=False)
   put(o,k,basis[o]+deltas[o][i])
   fc=k.driver_add('value');d=fc.driver;d.type='SCRIPTED'
   x=d.variables.new();x.name='z';x.type='SINGLE_PROP';x.targets[0].id=rig;x.targets[0].data_path='pose.bones["TORSO-Spine"].location[1]'
   lo=av[i-1] if i else .010;hi=av[i+1] if i<len(av)-1 else ctr+.02
   expr=f'max(0,min(1,(-z-{lo:.7f})/{ctr-lo:.7f}'+(f',({hi:.7f}+z)/{hi-ctr:.7f}'if i<len(av)-1 else '')+'))'
   d.expression=expr;assert d.is_simple_expression
  o.data.shape_keys.update_tag()
 update()
 return dict(garments=[o.name for o in g],samples=av)
