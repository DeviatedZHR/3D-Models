from pathlib import Path
exec(Path(__file__).with_name('ahSim.py').read_text('utf8').split('if __name__')[0].replace('ahB.npz','ahT5.npz'))
def fix(v,k,r):
 sign=1 if k=='0938' else -1
 amp=smooth((rest[k][:,2]-1160.)/86.)*smooth((237.-abs(rest[k][:,0]))/70.)
 dis=(5,-1.75,0.) if sign==1 else (-4,-2,0.)
 v[k]+=amp[:,None]*np.array(dis)[None,:]*r
def model(f):
 v=get(f)

 for k in a:v[d][data[k+'j']]=v[k][data[k+'i']]
 return v
def filt(k,G,frames,scale=1,md=1):
 i=tri[k];U=i[np.isin(i,G).any(1)]
 tests=[]
 for f in frames:
  v=model(f)
  for l in [d]:
   q=np.unique(U)
   j=tri[l]
   close=(np.linalg.norm(v[l][:,None]-v[k][q],axis=2).min(1)<27.)
   J=j[close[j].any(1)]
   tests.append((v[k],v[l],J.tolist(),BV.FromPolygons(v[l].tolist(),J.tolist(),all_triangles=True)))
 mask=np.isin(U,G)
 pts=U.ravel()
 def run(z):
  n=0
  for v,w,J,tr in tests:
   u=v[U]+mask[:,:,None]*z
   h=BV.FromPolygons(u.reshape(-1,3).tolist(),np.arange(len(pts)).reshape(-1,3).tolist(),all_triangles=True).overlap(tr)
   if h:
    b,c=np.array(h).T
    if np.any(np.linalg.norm(u[b,:,None]-w[np.array(J)[c]][:,None],axis=-1).min((1,2))>.001):
     return False
  return True
 Q=np.mgrid[-8:9,-8:9,-8:9].reshape((3,-1)).T*scale*.5
 end=[]
 for z in Q[np.argsort(np.linalg.norm(Q,axis=1))]:
  if run(z):
   good=[run(z+v) for v in np.concatenate((np.eye(3),-np.eye(3)))*.20]
   if all(good):end.append(z.tolist())
   if len(end)>=4:break
 print('best',k,G,end,flush=True)
for group in [[79,82],[2190,2191,2192,2195,2198],[2190,2191,2192],[2195,2198]]:
 filt('0940',group,[354,2636,2638,2640,2642,2690,2693,2696,2740,2741,2742,130,150,1738,1772,1806],.5)
