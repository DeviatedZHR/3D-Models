"""Upper hoop refit for the A3 base. V52.11. Units mm, D = -Y.
Only the upper ring and the outer return of the dark rail change.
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

def _fit(r):
 # Solve all meridians with one linear operator. Minimize displacement
 # plus squared third differences on the native angular lattice. The locked
 # central station and two side runs keep the crown seat and wing joints.
 n=np.arange(81)
 A=np.diff(np.eye(81),3,axis=0)
 G=np.eye(81)+100000*(A.T@A)
 ix=np.where((n>5)&(n<75)&(n!=40))[0]
 P=r[:,:81].transpose(1,0,2).reshape(81,-1)
 out=P.copy()
 out[ix]+=np.linalg.solve(G[ix][:,ix],P[ix]-G[ix]@P)
 res=r.copy()
 res[:,:81]=out.reshape(81,-1,3).transpose(1,0,2)
 return res
def shape(q,t):
 p=q.copy()
 # Reacquire video clearance at 5% of wing span above both wing ends.
 # Shared easing field vanishes at the peak and both base junctions.
 s=np.sin((np.arange(81)-4)*np.pi/72).clip(0,1)
 f=s**3*(1-s*s)*5.38
 w=np.array([0,0,0,0,.18,.48,.48,.48,.48,.52,.57,.9,1,1,1])
 a=_fit(q[t==2].reshape(-1,160,3))
 a[:,:81,2]+=1.2*f[None,:]*w[:,None]
 a[:,:81,1]-=f[None,:]*w[:,None]
 p[t==2]=a.reshape(-1,3)
 b=q[t==1].reshape(-1,160,3)
 w=np.array([1.,1.,1.,0.,0.,0.,0.,1.])
 p[t==1]=(b+w[:,None,None]*(_fit(b)-b)).reshape(-1,3)
 return p
def _arc(q,t):
 rail=q[t==2].reshape(15,160,3)[:,:81]
 # Channel 6 is the polished lip next to the central recessed groove.
 p=rail[6]
 v=np.diff(p,axis=0);v/=np.linalg.norm(v,axis=1,keepdims=True)
 turn3=np.rad2deg(np.arccos(np.clip((v[1:]*v[:-1]).sum(1),-1,1)))
 def turns(view):
  return np.rad2deg(np.diff(np.unwrap(np.arctan2(np.diff(view,axis=1),np.diff(rail[:,:,0],axis=1)),axis=1),axis=1))
 h=_project(rail.reshape(-1,3)).reshape(15,81)
 turn=turns(h)
 def rng(x):
  return [round(float(x.min()),3),round(float(x.max()),3)]
 return dict(rail_mm=np.round(p,4).tolist(),xy_mm=np.round(np.column_stack((p[:,0],h[6]-_project(q)[q[:,0].argmax()])),4).tolist(),
       turn_deg=np.round(turn[6],3).tolist(),turn3_deg=np.round(turn3,3).tolist(),
       peak3_deg=round(float(turn3.max()),3),range_deg=rng(turn[6]),
       right_deg=rng(turn[6,:39]),all_rail_deg=rng(turn),front_all_rail_deg=rng(turns(rail[:,:,2])),
       reversals=int((turn[6]<0).sum()))
def apply(objects):
 ob=objects['Metal'];me=ob.data;t=_tags(me)
 assert (t==1).sum()==1280 and (t==2).sum()==2400
 q=_get(me.vertices);pin=_get(objects['Pin'].data.vertices)
 p=shape(q,t);delta=p-q
 def put(v):
  a=((_get(v)+delta)*[.001,-.001,.001]).astype('f')
  v.foreach_set('co',a.ravel())
 put(me.vertices)
 if me.shape_keys:
  for k in me.shape_keys.key_blocks:put(k.data)
  me.shape_keys.update_tag()
 me.update()
 r=_get(me.vertices)
 assert np.array_equal(q[~np.isin(t,[1,2])],r[~np.isin(t,[1,2])])
 for k in [1,2]:
  assert np.array_equal(q[t==k].reshape(-1,160,3)[:,80:],r[t==k].reshape(-1,160,3)[:,80:])
 out=dict(before=measure(q,t,pin),after=measure(r,t,pin),changed=int(np.any(q!=r,axis=1).sum()),peak_mm=np.round(abs(r-q).max(0),5).tolist(),view='Orthographic, elevation 20.5 deg, above the chord of both wing tips. Arc is the polished lip, tag 2 row 6, +X to -X. Points [X,D,Z] and projected [X,H] in mm. Signed turn between consecutive segments, in degrees.',arc_before=_arc(q,t),arc_after=_arc(r,t))
 assert out['arc_after']['all_rail_deg'][0]>0 and out['arc_after']['peak3_deg']<5
 return out
