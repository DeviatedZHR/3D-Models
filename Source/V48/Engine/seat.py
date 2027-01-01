"""V48  Material-space arc bending, simulated thigh bridge, finite seat contact, bounded membrane strain."""
from pose import *
from membrane import govern,smooth_surface
from numba import njit
def smoothmax(x,y,d=.015):
 return .5*(x+y+np.sqrt((x-y)**2+d*d))
def engaged(m):
 # Hip flexion during a straight-knee bow is not a seated load.
 hi=np.maximum(m['hipL'],m['hipR'])
 knees=np.maximum(m['kneeL'],m['kneeR'])
 return np.maximum(ease(hi,1.025,1.405),ease(hi,.73,1.17)*ease(knees,.49,1.02))
def field(j,L,m,k):
 # Material coordinates follow rest lengths from the high waist, independent of capture type.
 p=xyz[sel(k)];x,y,z=p.T;D=-y
 a=np.arctan2(abs(x)*.72,D+.004)
 side=ease(a,.39,1.84);front=1-side
 mix=ease(x,-.085,.085)
 hL=m['hipL'][:,None];hR=m['hipR'][:,None]
 flex=blur(hL*mix+hR*(1-mix),.68)
 gate=ease(flex,.54,1.31)*ease(z,1.145,1.04)*engaged(m)[:,None]
 crouch=ease(np.minimum(hL,hR),.53,1.25)
 sp=m['spreadL'][:,None]*mix+m['spreadR'][:,None]*(1-mix)
 # Bend a longitudinal strip over a round fulcrum. Increase the bend radius at the inner gusset.
 # The high point advances with thigh slope, lifting the crease instead of teleporting the hem.
 # Drive the guide in the pelvis frame exactly once. Ease off the sweep at
 # the side seam and slide toward the hip as the thigh approaches end range.
 end=ease(flex,1.73,2.32)
 turn=np.maximum(0,flex-.102-.24*end*ease(a,.21,1.04))*front
 pivot=1.000+(.071-.019*end*ease(a,.24,1.10))*ease(flex,1.38,2.21)*front
 radius=.042+.017*side
 u=pivot-z
 arc=radius*turn
 after=np.maximum(0,u-.5*arc)*(1-front*(.28+.34*ease(flex,1.3,2.2)))
 phase=np.clip((u+.5*arc)/radius,0,turn)
 depth=np.minimum(u+.5*arc,0)*.205+radius*(1-np.cos(phase))+np.sin(turn)*after
 height=pivot+.5*arc-np.minimum(u+.5*arc,0)-radius*np.sin(phase)-np.cos(turn)*after
 # Keep the pleats and all offset layers on the same deformation field.
 norm=.105-.202*(z-1.035)
 dev=D-norm
 base=.105-.202*(pivot-1.035)
 ramp=ease(a,1.74,.69)
 width=ease(z,1.085,.799)
 s=side*ease(a,2.46,1.52)
 tx=x*(1+(.026+.35*np.clip(sp,-.09,.40))*width*(.9-.75*side))
 tx+=np.sign(x)*s*width*.010
 td=base+depth+dev*(.35+.65*np.cos(phase))
 tz=height+dev*.65*np.sin(phase)
 # The midline can fall between thighs with tension rising as the knees separate.
 sag=.163*ease(z,1.006,.766)*np.exp(-(x/.060)**2)*crouch*front*(1-.12*ease(sp,.08,.34))
 tz-=sag
 td-=.006*width*front+.30*sag
 sideDepth=D+.114*width*s
 td=td*ramp+(1-ramp)*sideDepth
 tz=tz*ramp+(1-ramp)*z
 # Keep the seat-side cloth free to fan outward behind the hip.
 tx+=.011*ease(a,1.53,2.61)*width*np.sign(x)*ease(abs(x),.0,.090)
 td-=.010*ease(a,1.56,2.7)*width
 lap=np.stack((tx,-td,tz),-1)
 # Pendulous rear hem, head-up from world vertical expressed in the pelvis frame.
 # During rising the posterior fabric must not inherit all of the pelvis pitch.
 vertical=m['pelvis_R'][:,2,:]
 drag=ease(vertical[:,1],-.06,.53)[:,None]*crouch
 reach=ease(y,-.004,.106)*ease(z,1.072,.774)
 drop=(.017*crouch+.058*drag)*reach
 lap-=vertical[:,None]*drop[...,None]
 lap[:,:,1]+=drop*.20
 return lap,gate,side,front,a
def form_seat(j,L,m,P):
 for k in (940,944,946):
  guide,w,*_=field(j,L,m,k)
  P[k]=(1-w[...,None])*P[k]+w[...,None]*limit(guide-L[k],.312)
def link(k):
 # Constant reference coordinates in each rest triangle, duplicated UV seams welded first.
 p=xyz[sel(k)]
 _,idx,col=np.unique(np.round(p,6),axis=0,return_index=True,return_inverse=True)
 t=col[tris(k)]
 t=t[np.min(p[idx[t],2],axis=1)<1.15]
 a,b,c=p[idx[t]].transpose(1,0,2)
 A=b-a;B=c-a;df=length(A);dx=dot(B,unit(A));dy=length(B-unit(A)*dx[:,None])
 yes=(dy>.00002)&(df>.00002)
 t=t[yes];df=df[yes];dx=dx[yes];dy=dy[yes]
 pairs=t[:,[0,1,1,2,2,0]].reshape(-1,2)
 pairs=np.unique(np.sort(pairs,axis=1),axis=0)
 i,j=pairs.T
 mask=i!=j
 i=i[mask];j=j[mask]
 W=csr_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),shape=(len(idx),len(idx)))
 W=W.multiply(1/np.maximum(1,np.asarray(W.sum(1)))).tocsr()
 return idx,col,t,df,dx,dy,W
link=lru_cache(None)(link)
@njit(cache=True)
def project(P,t,lengths,x,y):
 # Polar projection of the triangle gradient. Both singular values and determinant are bounded.
 result=np.zeros_like(P);counts=np.zeros(len(P[0]))
 for l in range(len(t)):
  for u in t[l]:counts[u]+=1
 for f in range(len(P)):
  for l in range(len(t)):
   ia,ib,ic=t[l];uv=lengths[l];s=x[l];h=y[l]
   A=(P[f,ib]-P[f,ia])/uv
   B=(P[f,ic]-P[f,ia]-s*A)/h
   g=A@A;j=B@B;v=A@B
   tr=g+j;disc=np.sqrt((g-j)**2+4*v*v)
   a=np.sqrt(max(1.e-10,.5*(tr+disc)));b=np.sqrt(max(1.e-10,.5*(tr-disc)))
   r=min(1.25,max(.84,a));q=min(1.24,max(.74,b))
   area=q*r;factor=np.sqrt(min(1.28,max(.82,area))/area)
   u1=factor*r/a-1;u2=factor*q/b-1
   if abs(u1)+abs(u2)<.00001:continue
   det=max(1.e-14,disc)
   m=.5*(u1+u2);n=.5*(u1-u2)
   aa=m+n*(g-j)/det;bb=m-n*(g-j)/det;ab=2*n*v/det
   for c in range(3):
    U=aa*A[c]+ab*B[c];V=ab*A[c]+bb*B[c]
    r1=U*uv;r2=U*s+V*h;C=(r1+r2)/3
    result[f,ia,c]-=C;result[f,ib,c]+=r1-C;result[f,ic,c]+=r2-C
  for k in range(len(counts)):
   if counts[k]:
    for c in range(3):result[f,k,c]/=counts[k]
 return result
def relax(k,X,active,n=6):
 idx,col,t,df,dx,dy,W=link(k)
 base=X[:,idx];T=np.ascontiguousarray(base)
 gate=active[:,idx,None]
 for i in range(n):
  d=project(T,t,df,dx,dy)
  # Fair the displacement and its Laplacian, retaining the small pre-shaped bind folds.
  lap=apply(W,T)-T
  restore=(base-T)*.059
  T=T+gate*(.98*d+.102*lap+restore)
 return T[:,col]
def contact(j,L,m,P,cv,body,region,push,samples):
 # A simplified shell is sampled from the rendered lining. Hands never modify the skeleton.
 waist=body[:,(region==1)|(region==4)]
 for k,arm,n in [(938,2,37),(939,3,64)]:
  surface=body[:,region==arm]
  base=cv[k];ax=j[:,n:n+1];mid=j[:,n+2:n+3];end=j[:,n+4:n+5]
  def near(a,b):
   line=b-a;return a+line*np.clip(dot(base-a,line)/dot(line,line),0,1)[...,None]
  d=near(ax,mid);e=near(mid,end);rad=base-np.where((length(base-d)<length(base-e))[...,None],d,e)
  delta=push(base,surface,unit(rad),.024,.003,.015,.032)
  cv[k]+=blur(delta,.81)*ease(xyz[sel(k)][:,2],1.38,1.306)[None,:,None]
 # Full bilateral and single-leg pressure evaluated against real skin / shorts and liner.
 leg=np.concatenate([L[849],L[850],body[:,region>=4]],1)
 grav=m['pelvis_R'][:,2,:]
 # Relative ground normal and bottom of posterior shorts under the hip. Conservative stationary seat estimate.
 hip_min=np.min(np.einsum('fij,fj->fi',L[850]-bind[1],grav),axis=1)
 sit=ease(np.minimum(m['hipL'],m['hipR']),.80,1.47)*ease(np.minimum(m['kneeL'],m['kneeR']),.80,1.39)
 height=m['hip_world_z']+hip_min-.011
 if np.max(sit)>.10:
  ref=np.percentile(height[sit>np.max(sit)*.90],7)
 else:ref=-10.
 seat=np.minimum(ref,height)-m['hip_world_z']
 # A supplied support plane is scene metadata. Negative infinity means no prop.
 if 'plane' in m:
  plane=float(m['plane'][0])
  if plane<=-1:sit*=0;seat[:]=-2.
  else:
   seat=plane-m['hip_world_z']
   sit*=ease(height-plane,.065,.0)
 m['estimated_seat_plane']=seat+m['hip_world_z'];m['seat_contact']=sit
 surf={}
 for k in (946,944,940):
  p=xyz[sel(k)];x,y,z=p.T
  guide,w,side,front,a=field(j,L,m,k)
  E=xyz[sel(k)]
  flex=m['hipL'][:,None]*ease(x,-.085,.085)+m['hipR'][:,None]*(1-ease(x,-.085,.085))
  # Retain the pressure result for freely hanging cloth. Load-bearing lap follows the thigh arc.
  transfer=w*ease(flex,.6,1.12)
  X=cv[k]+transfer[...,None]*((L[k]+P[k])-cv[k])
  # Continuous body normals around the waist, transitioning into the inclined support of a raised thigh.
  outward=unit(np.stack([x*.62,y-.008,0*x],-1))
  radial=outward[None]+np.zeros_like(X)
  waistmask=ease(z,1.225,1.16)*ease(z,.90,1.027)
  intercept=push(X,waist,radial,.027,.006,.04,.066)
  X+=blur(intercept,.72)*waistmask[None,:,None]
  gate=transfer*ease(z,1.13,1.035)
  if not np.any(gate>.00001):cv[k]=X;continue
  g=ease(a,.48,1.31)*ease(a,2.37,1.52)
  c=np.broadcast_to(np.sign(x)*g,flex.shape)
  F=1-ease(a,.89,1.60)
  N=unit(np.stack([c*1.29,-np.sin(flex)*0.-np.cos(flex)*F*.87+ease(a,1.49,2.37),np.sin(flex)*F],-1))
  # Include differential thickness of the three layers.
  margin={946:.013,944:.019,940:.025}[k]
  y0=X.copy()
  for i in range(3):
   if i<2:
    X=relax(k,X,gate,3 if i==0 else 2)
   # A finite normal tube permits contact with the lower thigh while resisting attraction to the knee.
   dt=push(X,leg,N,.022,margin,.089,.125)
   X+=blur(dt,.62)*gate[...,None]
   if k!=946:
    near=np.concatenate(list(surf.values()),axis=1)
    layer=push(X,near,N,.027,.006,.029,.043)
    X+=blur(layer,.64)*gate[...,None]*.91
   # Plane is only active behind the legs, within the estimated usable seat footprint.
   q=np.einsum('fij,fj->fi',X-bind[1],grav)
   cover=ease(y,-.075,.054)[None]*ease(abs(x),.266,.19)[None]
   dy=np.maximum(0,seat[:,None]-q+(.009 if k==946 else .004))*cover*sit[:,None]
   X+=dy[...,None]*grav[:,None,:]
   X[:,:,1]+=dy*.33;X[:,:,0]+=dy*.24*np.tanh(x/.124)
  # Limit short-wavelength vibration of correction without filtering the torso.
  out=y0+blur(X-y0,.66)
  factor=blur(ease(np.maximum(m["hipL"],m["hipR"]),.63,1.24),.67)[:,None]
  active=factor*ease(z,1.155,1.04)
  out=out+active[...,None]*(smooth_surface(k,out,.024)-out)*.96
  out=govern(out,k,active,factor,43,1.265)
  out=out+active[...,None]*(smooth_surface(k,out,.019)-out)*.92
  high=ease(np.maximum(m['hipL'],m['hipR']),1.04,1.42)[:,None]
  if high.max()>0:
   a1=high*ease(z,1.075,.973)
   # A second support contact after membrane projection. Regularize pressure on the material sheet.
   corr=push(out,leg,N,.028,.010,.041,.076)
   correction=smooth_surface(k,blur(corr,.72),.015)
   out+=a1[...,None]*correction*.98
   if k==946:
    # Front panel hangs under gravity between the two leg contacts. Arc reserve is taken from the pleats.
    load=ease(z,.985,.774)*np.exp(-(x/.067)**2)*ease(y,-.074,-.125)
    trough=.061*load*high*ease(np.minimum(m['hipL'],m['hipR']),1.03,1.60)[:,None]
    out-=trough[...,None]*grav[:,None]
   if k in (940,944):
    # A short tangential slide from the sleeve centre maintains the cuff-to-wrist relationship.
    for hand,sgn in ((941,1),(942,-1)):
     target=cv[hand][:,::4]
     away=out-target.mean(1,keepdims=True)
     away[:,:,2]*=.52
     a2=push(out,target,unit(away),.041,.010,.039,.066)
     out+=a1[...,None]*ease(sgn*x,.01,.116)[None,:,None]*smooth_surface(k,blur(a2,.72),.026)
   out=govern(out,k,a1,high,17,1.46)
   out=out+a1[...,None]*(smooth_surface(k,out,.014)-out)*.50
  # Let only the free posterior edge hang. Inside the estimated contact
  # patch the load is borne by the seat; outside it the back hem drops.
  posterior=ease(y,.019,.105)*ease(z,1.004,.775)
  dpos=out-bind[1]
  elev=dot(dpos,grav[:,None])
  aft=unit(np.array([0.,1.,0.])[None]-grav*grav[:,1,None])
  rear=dot(dpos,aft[:,None])
  radial=length(dpos-elev[...,None]*grav[:,None])
  free=ease(rear,.096,.160)*ease(radial,.105,.164)
  bend=blur(ease(np.maximum(m['hipL'],m['hipR']),.14,.95),.8)[:,None]
  # The sole rear relaxation is evaluated here, before the sleeve and trim solves.
  # Keep the original rear ease in a single support-limited expression.
  desired=(.022+.071*bend+.066*ease(grav[:,1],.01,.53)[:,None])*posterior
  room=np.maximum(0.,elev-seat[:,None]-.004)
  dist=free*desired+(1-free)*np.minimum(desired,room)
  out-=blur(dist,.66)[...,None]*grav[:,None]
  out+=.009*(posterior*bend)[...,None]*aft[:,None]
  if k==946:
   # Sheet between opposing thigh surfaces. Release reserve in the pleats
   # near the hem under gravity, draw the bridge back to maintain length.
   flexion=blur(ease(np.minimum(m['hipL'],m['hipR']),.58,1.64)*ease(np.minimum(m['kneeL'],m['kneeR']),.54,1.37),.76)
   separation=length(j[:,103]-j[:,111])
   width=.062+.015*ease(separation,.162,.322)
   u=ease(z,.994,.765)*ease(y,-.042,-.131)
   bridge=np.exp(-(abs(x)[None]/width[:,None])**2.45)
   reserve=flexion[:,None]*u*bridge
   stage=.168*reserve
   out-=(stage[...,None])*grav[:,None]
   out+=(.075*stage)[...,None]*aft[:,None]
   # Thigh clearance after the unsupported span has been released.
   band=flexion[:,None]*u*ease(abs(x),.024,.052)
   # Keep the medial fabric in the valley between the two bent knees.
   medial=np.exp(-((abs(x)-.049)/.038)**2)*ease(abs(x),0,.038)
   out[:,:,0]-=.007*flexion[:,None]*u*medial*np.sign(x)[None]
   forward=.032*flexion[:,None]*u*medial
   out-=forward[...,None]*aft[:,None]
   lift=push(out,leg,N,.033,.011,.062,.105)
   out+=band[...,None]*smooth_surface(k,blur(lift,.68),.018)
  # Short strain projection after contact. Protect the region near the stitches.
  mask=ease(z,1.09,.968)*high
  if high.max()>.0001:
   out=relax(k,out,mask,3)
   out=govern(out,k,mask,high,9,1.32)
  cv[k]=out
  surf[k]=out[:,samples(k,.010)]


