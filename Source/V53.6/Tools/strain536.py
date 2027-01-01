from visual536 import *
e=k.edges(short)
knot=[1,1.12,1.28,1.46,1.78,2.]
pal=np.array([[97,129,165],[48,171,170],[168,212,154],[255,205,93],[235,117,65],[174,46,69]])
for n,v0 in [('T1',old),('U1',w)]:
 r=k.lens(v0[0,e[:,1]]-v0[0,e[:,0]])
 for f in (0,37,130,140,145,150,160,163):
  vp=v0[f];ratio=k.lens(vp[e[:,1]]-vp[e[:,0]])/r
  p=np.ones(len(vp));np.maximum.at(p,e.ravel(),np.repeat(ratio,2))
  c=np.stack([np.interp(p,knot,h) for h in pal.T],1).astype('f')
  ctr=(vp[sc:].min(0)+vp[sc:].max(0))*.5
  for a in (18,158):
   rgba(n+'-h'+str(f)+'x'+str(a),vp,short,a,498,(758,646),ctr,c,2,95)
  print(n,f,ratio.max(),flush=True)
