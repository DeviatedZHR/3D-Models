"""C1: elbow timing, transferred cloth pressure and full distal collision envelope.
The projection is global in time. No action/frame arguments in its objective.
"""
from project import *
def clothing(c,orig):
 # Construct C's final primary outfit surfaces in mm. Use a material proxy only to
 # discourage burying the distal limb in the garment, never as a signed cloth SDF.
 with np.load(P/f'pack/{c}_C.npz')as f:
  a=f['anim'];idx=f['B_idx'];d=f['B_dx']
  assert np.array_equal(orig,f['anim_orig'])
 R,B=gl.matrices(a)
 out=[]
 for k in (940,944,946):
  x=gl.skin(R,B,k)*1000
  sel=gl.sel(k);inc=(idx>=sel.start)&(idx<sel.stop)
  x[:,idx[inc]-sel.start]+=d[:,inc]*.01
  keep=np.unique(np.round(gl.xyz[sel]*1000/6),axis=0,return_index=True)[1]
  out.append(x[:,keep])
 return np.concatenate(out,axis=1)
def field(a,q0,shell):
 # Three soft tissue regions along the segment. Surface samples inside capsule
 # proxies produce at most 6 mm of preferred clearance, no hard wrist target.
 E,W,C,J,jac,g=a.fk(q0)
 Pm=W+mv(C,a.palm)
 rows=[]
 for label,base,end,rad,wt in [('arm',E,W,39.,1.5),('palm',W,Pm,26.,1.05),('finger',Pm,W+2.35*(Pm-W),19.,.75)]:
  axis=end-base;z=dot(axis,axis)
  lam=np.clip(dot(shell-base[:,None],axis[:,None])/z[:,None],.05,.95)
  d=base[:,None]+lam[:,:,None]*axis[:,None]-shell
  l=norm(d,axis=2);w=np.maximum(0,rad-l)**1.6
  total=w.sum(1)
  h=np.maximum(total,1.e-6)
  direction=(unit(d)*w[:,:,None]).sum(1)/h[:,None]
  center=(lam*w).sum(1)/h
  desired=unit(direction)*np.minimum(6.,np.maximum(0,rad-l.min(1)))[:,None]
  strength=wt*np.minimum(1,total/90)*np.minimum(1,norm(direction,axis=1)*2)
  rows.append((label,center[:,None],base+axis*center[:,None]+desired,strength))
 return rows
def prepare(a,q0,X,shell):
 a.soft=field(a,q0,shell)
 extra=np.setdiff1d(np.flatnonzero(np.isin(drive.reg,[6+a.s,8+a.s])),a.ids)
 a.extra=extra;a.arm=drive.reg[extra]==6+a.s
 f=drive.body;w=f['weights'][extra];bn=f['ids'][extra]
 R,B=gl.matrices(a.a)
 target=41+27*a.s
 handweight=w*(bn>=target)
 a.he=np.zeros((a.n,len(extra),3))
 for k in range(4):
  j=bn[:,k]
  a.he+=handweight[:,k][None,:,None]*(mv(R[:,j],(f['pos'][extra].astype(float)-gl.bind[j])[None])*1000+B[:,j]*1000-a.W[:,None])
 a.fe=X[:,extra]-a.W[:,None]-a.he
 a.bias=np.zeros_like(a.fe)
def refine(a,q,q0,u,ids,grads,rhs,k):
 E,W,C,J,jac,g=a.fk(q)
 # The elbow centre has a shoulder Jacobian only. Penalize elbow/wrist speed
 # magnitude, not just endpoint position. No filtering of the source motion.
 Je=blocks(jac(E)*np.array([1,1,1,0,0,0,0])[None,None,:])
 Jw=blocks(J)
 for Y,T,j,w in [(E,a.E,Je,31.),(W,a.W,Jw,9.)]:
  vel=a.D1@Y
  u.add(blocks(unit(vel)[:,None,:])@a.D@j,norm(a.D1@T,axis=1)-norm(vel,axis=1),w)
  u.add(a.D@j,a.D1@(T-Y),2.6 if j is Je else 1.4)
  u.add(a.DD@j,a.D2@(T-Y),5.0)
 # Stabilize the elbow relative to the moving shoulder and damp orientation
 # impulses caused by switching nearest features. Do not key the wrist.
 u.add(Je,a.E-E,.67)
 u.add(kron(a.D2,7),-a.D2@q,335.)
 u.add(kron(a.D1,7),-a.D1@q,82.)
 palm=W+mv(C,a.palm)
 for lab,t,target,strength in a.soft:
  if lab=='arm':
   p=E+t*(W-E);j=Je+sp.diags(np.repeat(t[:,0],3))@(Jw-Je)
  else:
   v=t if lab=='palm' else 1.+1.35*t
   p=W+v*(palm-W);j=blocks(jac(p))
  u.add(j,target-p,strength)
 # Wrist-band skinning is exact. Forearm residual updated from V49 full adapt.
 U=exp(q[:,:3])@exp(q[:,3:4]*a.h)
 he=a.he@C.swapaxes(1,2)
 x=W[:,None]+he+a.fe@U.swapaxes(1,2)
 if k in (0,4,8,10,11):
  cand=retarget(a.a,q,a.s)
  raw=body(cand)
  a.bias=raw[:,a.extra]-x
  a.obs=[obstacle(v) for v in raw]
 x=x+a.bias
 band=1000;fore=1000
 for i in range(a.n):
  data=query(np.ascontiguousarray(x[i]),*a.obs[i],105.,True);gap=data[:,0]
  band=min(band,gap[~a.arm].min());fore=min(fore,gap[a.arm].min())
  cand=np.flatnonzero(gap<9.5)
  used=[]
  for j in cand[np.argsort(gap[cand])]:
   if used and np.min(np.sum((x[i,used]-x[i,j])**2,1))<6**2:continue
   used.append(j)
   if len(used)>=14:break
  if used:
   grads.extend(constraints(i,x[i,used],he[i,used],data[used,1:4],a,E,W,g))
   ids.extend([i]*len(used));rhs.extend((1.65-.65*a.sup[i])-gap[used])
 return dict(band=round(band,4),fore=round(fore,4))
def run(c):
 t=time.perf_counter();h=refs(c);orig,src,x,obs=scene(c)
 Q=np.load(P/'ik'/f'{c}_C.npz')['q'];shell=clothing(c,orig)
 history=[];allq=[];anim=orig.copy()
 for s in [0,1]:
  a=Arm(orig,s,x,obs,'auto');setup(a,src);setup_hand(a);prepare(a,Q[s],x,shell)
  q,log=optimize(a,Q[s],'C1',refine)
  history.append(dict(side=s,log=log));allq.append(q)
  anim=retarget(anim,q,s)
  del a
 assert refs(c)==h
 savez(P/'ik'/f'{c}_C1.npz',q=allq,anim=anim)
 write(P/'ik'/f'{c}_C1.json',dict(time_s=time.perf_counter()-t,details=history))
if __name__=='__main__':run(sys.argv[1])
