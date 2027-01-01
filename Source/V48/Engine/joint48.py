"""Coupled inner arm / sleeve / jacket corridor. Posed coordinates in pelvis space."""
from pose import *
from tissue import kernels,spread
from contact import push,samples
from membrane import smooth_surface
def sleeve_fields(j,k,sg,a):
 axis=unit(bind[a+4]-bind[a]);rest=xyz[sel(k)];t=(rest-bind[a])@axis
 # Local contact frame leans from upper chest towards the forearm.
 near=(j[:,a+2]*.67+j[:,a+4]*.33).copy()
 near[:,0]+=sg*.069;near[:,1]*=1.23;near[:,2]=0
 lateral=unit(blur(near,.81))
 gate=ease(rest[:,2],1.31,1.245)*ease(t,.012,.053)
 return t,lateral,gate
def dual(j,C,m,targets,inspect=None,torso=None):
 coat=(940,944,946)
 for sg,k,c,a in [(1,938,941,37),(-1,939,942,64)]:
  T=C[k];p=xyz[sel(k)];fit=targets[k]
  t,n,gate=sleeve_fields(j,k,sg,a)
  if inspect is not None:inspect['fit'+str(k)]=fit.copy()
  K=kernels(p,.021)
  # The arm support is sampled on a true section. Keep the cap sewn at the top.
  fold=blur(ease(angle(j[:,a+2]-j[:,a],j[:,a+4]-j[:,a+2]),.84,1.44),.82)
  n=n[:,None]
  medial=unit(fit-(j[:,a+2:a+3]+unit(j[:,a+4:a+5]-j[:,a+2:a+3])*(t-.247)[None,:,None]))
  distal=ease(t,.227,.314)
  seam=ease(t,.007,.047)
  fit=T+(fit-T)*seam[None,:,None]
  mask=ease(t,.035,.10)*ease(t,.404,.341)
  # Move the facing of the coat where the inner and outer boundaries disagree.
  # A narrow pressure band dissipates into the main garment. The lap below
  # the wrist and the shoulder stitching remain fixed.
  S=fit[:,samples(k,.011)]
  for u in coat:
   x,y,z=xyz[sel(u)].T
   h=ease(z,.916,1.01)*ease(z,1.294,1.224)*ease(sg*x,.032,.092)*ease(abs(y),.155,.075)
   I=h>.001
   if not np.any(I):continue
   body=C[u][:,I]
   pressure=push(body,S,-n,.046,.010,.060,.121)
   shrink=spread(kernels(xyz[sel(u)][I],.025),pressure,.55,.65)
   dist=np.stack([cKDTree(y).query(x)[0]for x,y in zip(body,torso)])
   room=np.maximum(0,dist-.007)
   amount=room*(-np.expm1(-1.42*length(shrink)/np.maximum(1e-5,room)))
   C[u][:,I]+=(h[I][None,:]*amount*(1-.68*fold[:,None])*ease(y[I],-.108,-.052)[None,:])[...,None]*unit(shrink)
  shell=np.concatenate([C[u][:,samples(u,.010)]for u in coat],1)
  # Solve the outer wall and interior corridor repeatedly. Give a little
  # in the medial folds, retain the outer crests and align with the cuff.
  X=fit.copy()
  for it in range(3):
   away=push(X,shell,n,.039,.007,.060,.135)
   delta=spread(K,away,.66,.76)
   corr=X-fit
   restoring=-corr*ease(length(corr),.008,.054)[...,None]
   X=X+(1.1 if it<2 else .95)*gate[None,:,None]*delta
   if it!=2:X+=restoring*mask[None,:,None]*.62
  # Reserve the room that survived the previous outer solve on the medial wall.
  old=dot(T-X,n)
  allow=ease(t,.024,.073)*ease(t,.404,.36)
  X+=n*(np.maximum(old,0)*allow[None]*.07)[...,None]
  # When the elbow is flexed, a displacement along shoulder-to-hand can
  # wrongly strip the sleeve off the posterior arm. Increase radial stiffness.
  fixed=ease(t,.016,.071)*ease(t,.359,.287)
  posterior=ease(p[:,1],-.022,.030)
  hold=fold[:,None]*fixed[None,:]*(.68+.32*posterior[None])
  X+=(fit-X)*hold[...,None]
  C[k]=X
 return C
def follow(j,C,m,hands):
 # Recheck scarf and cuff clearance after the last seam movement.
 for sg,k,c,a in [(1,938,941,37),(-1,939,942,64)]:
  p=xyz[sel(c)]
  n=unit(C[c].mean(1)-j[:,2]);n[:,2]*=.27;n=unit(n)[:,None]
  obs=np.concatenate([C[u][:,samples(u,.012)]for u in (940,944,946)],axis=1)
  hit=push(C[c],obs,n,.043,.008,.026,.077)
  C[c]+=spread(kernels(p,.032),hit,.45,.72)*.82

