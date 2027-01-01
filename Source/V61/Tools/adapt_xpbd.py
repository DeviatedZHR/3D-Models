"""Small damped XPBD rig. Solver inputs comprise pose arrays only, no tags, frame ranges or shot metadata.
On an animated garment, pass only the smooth low-frequency residual to the common layer carrier.
References: PhysicsResearch/constraints.py and OpenCloth541B shared hems, PositionBasedDynamics.
"""
import numpy as np
def adapt_proxy61(d,fps):
 steps=max(1,int(np.ceil(96./fps)))
 p=d['pel'];ch=d['chest'];leg=d['legs'];arm=d['shoulder'];r=d['root'];theta=d['yaw'];N=len(r)
 # Co-moving inertial reference. The garment is already gravity-shaped at equilibrium.
 z=np.zeros((N,3,3));z[:,0,0]=z[:,1,1]=np.cos(theta);z[:,1,0]=np.sin(theta);z[:,0,1]=-np.sin(theta);z[:,2,2]=1.
 points=np.arange(12)*2*np.pi/12
 rings=np.concatenate([np.stack((w*np.cos(points),h*np.sin(points)-.008,np.full(12,y)),1) for w,h,y in [(.138,.10,.997),(.179,.125,.896),(.221,.160,.79)]])
 spine=np.array([0.,-.0285,1.0391])
 hips=np.array([[.07633,-.00217,.95253],[-.07633,-.00217,.95253]])
 centers=(hips-spine)@p.transpose(0,2,1)+spine
 tips=centers+leg*.39353
 target=(rings-spine)@p.transpose(0,2,1)+spine
 extra=.29*(ch[:,:,2]-p[:,:,2])+.037*(arm.mean(1)-arm[:1].mean(1))
 # Motion of spine and arms feeds the suspended mass, never the stance solver.
 ref=r[:,None,:]+(target+extra[:,None,:])@z.transpose(0,2,1)
 def grad(x):return np.gradient(x,axis=0)*fps
 acc=np.clip(grad(grad(ref))@z,-21.,21.)
 acc=(np.vstack([acc[:1],acc[:-1]])+2.*acc+np.vstack([acc[1:],acc[-1:]]))*.25
 # Edge, diagonal, vertical and two-hop chord constraints. Compliance is scaled by dt squared.
 edges=[]
 for k in (12,24):
  for j in range(12):
   for ofs,layer,comp in [(1,k,.00022),(2,k,.0016),(0,k-12,.00013),(1,k-12,.00063),(-1,k-12,.00063)]:
    edges.append((k+j,layer+(j+ofs)%12,comp))
 i,j,compliance=np.array(edges).T;i=i.astype(int);j=j.astype(int)
 def norm(x):return np.maximum(np.sqrt(np.sum(x*x,axis=-1)),1.e-9)
 inv=np.repeat([0.,.55,1.],12)
 rest=norm(rings[i]-rings[j]);dt=1./(steps*fps);alpha=compliance/(dt*dt)
 def clamp(x,lo,hi):return np.maximum(lo,np.minimum(hi,x))
 pos=target[0].copy();vel=np.zeros_like(pos)
 out=[];contacts=0;stretch=[];guide=1./(dt*dt*950.)
 # Bending along the three material rings. Penalise the change in the
 # second difference from the posed rest profile. A soft hinge preserves
 # the flare while still allowing tangential movement and settling.
 alpha_b=.00043/(dt*dt)
 for ix in range(N):
  for it in range(steps):
   def sub(y):return y[max(0,ix-1)]+(y[ix]-y[max(0,ix-1)])*((it+1)/steps)
   g=sub(target);a=sub(centers);u=sub(tips)-a
   pre=pos.copy()
   vel*=np.exp(-dt*12.);vel-=dt*sub(acc)*inv[:,None]*.69
   pos+=dt*vel;pos[:12]=g[:12]
   lam=np.zeros(len(i));lg=np.zeros_like(pos);lb=np.zeros((12,3))
   for rep in range(5):
    q=pos[i]-pos[j];length=norm(q)
    step=-(length-rest+alpha*lam)/(inv[i]+inv[j]+alpha)
    lam+=.58*step;delt=(.58*step/length)[:,None]*q
    np.add.at(pos,i,inv[i,None]*delt);np.add.at(pos,j,-inv[j,None]*delt)
    diff=pos-g
    bend=diff[24:]-2*diff[12:24]+diff[:12]
    dl=-(bend+alpha_b*lb)/(1.+4.*.55+alpha_b)
    lb+=dl;pos[12:24]-=1.1*dl;pos[24:]+=dl
    corr=-(pos-g+guide*lg)/(inv[:,None]+guide)
    lg+=corr;pos+=inv[:,None]*corr
    # Tapered thigh capsules, shared by all layers. Root row stays pinned.
    h=pos[12:,None,:]-a[None,:,:]
    t=clamp((h*u).sum(2)/(u*u).sum(1),0.,1.)
    q=h-u[None,:,:]*t[:,:,None];dist=norm(q)
    delta=np.maximum(0.,.089-.028*t-dist)
    pos[12:]+=(q*(delta/dist)[:,:,None]).sum(1)
    if rep==4:contacts+=int((delta>0).sum())
   vel=(pos-pre)/dt
   stretch.append(np.max(np.abs(norm(pos[i]-pos[j])/rest-1)))
  residual=pos[24:]-g[24:]
  # Four weight zones, bicontinuous on the panel seams. Preserve intentionally modelled folds.
  offsets=[residual[[10,11]].mean(0),residual[[7,8]].mean(0),residual[[1,2]].mean(0),residual[[4,5]].mean(0)]
  out.append(np.asarray(offsets))
 arr=np.stack(out);assert np.isfinite(arr).all()
 # A spinning hem is carried outward by angular velocity and trails
 # angular acceleration. The two quadrants near a bent knee have less free travel.
 rate=grad(theta)
 curl=np.array([[.65,-.76],[-.65,-.76],[.65,.76],[-.65,.76]])
 tw=np.stack([-curl[:,1],curl[:,0]],axis=1)
 flare=np.tanh((rate/3.6)**2)[:,None,None]
 extra=flare*.0065*curl-.0032*np.tanh(grad(rate)/15.)[:,None,None]*tw
 arr[:,:,:2]+=extra
 limit=np.array([.011,.013,.007])
 hem=limit*np.tanh(arr/limit)
 thigh=np.clip(-leg[:,:,1],0,1)
 hem[:,:2]*=(1.-.57*thigh**3)[:,:,None]
 # A two-stage inertial response, one oscillation time per feather layer.
 rate=grad(theta);lean=ch[:,1,2];tilt=ch[:,0,2]
 wings={}
 for side,sign in [('L',1),('R',-1)]:
  for level,w in [('U',14.),('D',10.)]:
   goal=np.stack((.13*lean-.25*arm[:,0 if side=='L' else 1,1]-.35*hem[:,:,1].mean(1)-.003*acc[:,6,1],
     -.095*tilt-.004*acc[:,0,0]-.007*sign*acc[:,0,2],-.046*rate+.069*sign*(ch[:,1,2]-arm[:,0 if side=='L' else 1,1])),1)
   x0=goal[0].copy();v0=np.zeros(3);qs=[]
   for q in goal:
    for j in range(steps):
     v0+=dt*(w*w*(q-x0)-1.35*w*v0);x0+=dt*v0
    qs.append(.15*np.tanh(x0/.15))
   wings['V36-Wing-'+level+'.'+side]=np.array(qs)
 return hem,wings,dict(hinges=12,pivot_deg_s=float(np.max(np.abs(rate))*180/np.pi),vertices=36,links=len(edges),n=N,substeps=steps,iterations=5,contacts=contacts,peak_proxy_strain=float(max(stretch)),max_hem_mm=float(norm(hem).max()*1000),rms_hem_mm=float(np.sqrt((hem**2).sum(2).mean())*1000))
