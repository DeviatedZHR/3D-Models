"""V52.10 • Refine the C3+D3 hoop while retaining its front/back relief and mount.
Coordinates are millimetres, +D = Blender -Y. Only Metal is changed.
"""
import numpy as np
def _s(a):
 a=np.clip(a,0.,1.)
 return a*a*(3.-2.*a)
def _tags(me):
 t=np.full(len(me.vertices),-1,dtype=np.int32)
 for f in me.polygons:t[list(f.vertices)]=me.attributes['H21_part'].data[f.index].value
 assert np.all(t>=0)
 return t
def _get(v):
 a=np.empty((len(v),3),'f')
 v.foreach_get('co',a.ravel())
 return a*[1000.,-1000.,1000.]
def _project(q):
 p=np.radians(20.5)
 return q[:,2]*np.cos(p)-q[:,1]*np.sin(p)
def measure(q,t,pin):
 # Orthographic local view from 20.5 degrees above the horizontal.
 # Roll removed by using wing-tip axis as u and the perpendicular as v.
 h=_project(q)
 w=np.argmax(q[:,0]);l=np.argmin(q[:,0])
 a=np.array([q[l,0],h[l]]);b=np.array([q[w,0],h[w]])
 W=np.linalg.norm(b-a);m=.5*(a+b);ux=(b-a)/W;uy=np.array([-ux[1],ux[0]])
 uv=(np.stack((q[:,0],h),axis=1)-m)@np.stack((ux,uy),axis=1)/W
 cap=(np.stack((pin[:,0],_project(pin)),axis=1)-m)@uy/W
 d=dict(wing_mm=round(float(q[w,0]-q[l,0]),4),star_above_wing_pct=round(float(uv[t==4,1].max()*100),3),star_to_tongue_pct=round(float((uv[t==4,1].max()-cap.min())*100),3))
 ring=uv[t==2].reshape(-1,160,2)
 # Exact strip intersections. Across a projected annulus the extrema occur on its edge loops.
 for height in [.03,.05]:
  u,v=ring.transpose(2,0,1)
  U=np.roll(u,-1,axis=1);V=np.roll(v,-1,axis=1);mask=(v>height)!=(V>height)
  cut=u[mask]+(U[mask]-u[mask])*(height-v[mask])/(V[mask]-v[mask])
  d['ring_'+str(int(height*100))+'pct']={'outer':round(float(np.ptp(cut)*100),3),'inner':round(float((cut[cut>0].min()-cut[cut<0].max())*100),3)}
 return d
def shape(q,t):
 p=q.copy()
 x,d,z=q.T;u=np.abs(x)
 # Use the base rail height as a common parameter on each meridian.
 # Carry all bevels and dark recessed grooves together, without pinching the rails.
 for label in [1,2]:
  ids=np.flatnonzero(t==label).reshape(-1,160)
  theta=np.arange(160)*(2*np.pi/160)
  s=np.sin(theta)
  amt=.045+.063*_s((s+.20)/.72)
  amt*=.46+.54*_s((s+.82)/.64)
  if label==1:
   # Taper toward the fixed centre and its two mount points.
   gain=np.array([1.,1.,.96,.55,.15,0.,0.,1.])
  else:
   gain=np.array([1.,1.,1.,1.,1.,.97,.96,.95,.94,.94,.94,.94,.94,.94,.94])
  p[ids,0]*=1.-gain[:,None]*amt
 # Narrow the join of the outer petals with the central point and lengthen its silhouette.
 for label in (4,5,9,13):
  a=(t==label)
  f=_s((z[a]-1325.)/37.)
  p[a,2]+=3.2*f
  p[a,1]-=.55*f
  p[a,0]*=1.-(.064 if label in (4,13) else .035)*_s((z[a]-1324)/18)
 # Smooth the blade-to-rim transition. The roots, terminal points and rear ledge stay seated.
 for label in [6,10]:
  ids=np.flatnonzero(t==label).reshape(-1,9)
  m=np.array([0.,.14,.27,.52,.78,1.,1.,.95,.75,.52,.2,.05,0.])
  p[ids,0]-=np.sign(x[ids])*m[:,None]*2.10
  p[ids,2]+=m[:,None]*.55
 # The fine gold crescent stems from the right rail.
 a=t==14
 p[a,0]-=3.45
 return p
def apply(objects):
 ob=objects['Metal'];me=ob.data;t=_tags(me)
 assert (t==1).sum()==1280 and (t==2).sum()==2400
 q=_get(me.vertices);pin=_get(objects['Pin'].data.vertices)
 p=shape(q,t)
 assert np.array_equal(p[np.isin(t,[0,3,7,8,11,12])],q[np.isin(t,[0,3,7,8,11,12])])
 assert np.array_equal(p[[q[:,0].argmin(),q[:,0].argmax()]],q[[q[:,0].argmin(),q[:,0].argmax()]])
 delta=p-q
 def put(v):
  a=((_get(v)+delta)*[.001,-.001,.001]).astype('f')
  v.foreach_set('co',a.ravel())
 put(me.vertices)
 if me.shape_keys:
  for k in me.shape_keys.key_blocks:put(k.data)
  me.shape_keys.update_tag()
 me.update()
 r=_get(me.vertices)
 return dict(before=measure(q,t,pin),after=measure(r,t,pin),changed=int(np.any(q!=r,axis=1).sum()),peak_mm=np.round(abs(r-q).max(0),5).tolist(),view='Orthographic, elevation 20.5 deg, relative to both wing tips. At +3%W and +5%W, measure inner and outer spans of the raised metal rail in %W.')
