"""Technical close-up, actual evaluated geometry of the hand/forearm, thigh and lining. Beauty render remains fully dressed."""
from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
a=json.loads((v/'checkD.json').read_text())['frames']
metrics={}
for tag,src in [('D','../v395/approved'),('Final','final')]:
 s=load(v/(src+'.blend'))
 for h,t0 in [(0,895),(1,1055)]:
  sel0=[sel(n) for n in ['手掌与前臂.'+'LR'[h],'双腿 ·','35 · 安全']]
  face=[tris(o) for o in sel0]
  L=[f.tolist() for f in face];info=[]
  for t in range(t0,t0+36):
   s.frame_set(t);X=[P(o) for o in sel0];r=np.asarray(a[str(t)]['J'][h])
   kdt=BVHTree.FromPolygons(X[0].tolist(),L[0],all_triangles=True)
   hit=[];stats=[];close=[]
   for l in [1,2]:
    skin=BVHTree.FromPolygons(X[l].tolist(),L[l],all_triangles=True)
    pairs=kdt.overlap(skin);hit.extend(q[0]for q in pairs)
    prox=[skin.find_nearest(q)[3]for q in X[0][::8].tolist()]
    stats.append([len(pairs),round(float(min(prox)),4)])
   metrics[tag+str(t)]=stats
   mu=np.array([.77 if not h else -.72,.62 if not h else -.7,.16]);mu/=np.linalg.norm(mu)
   rt=np.cross([0,0,1],mu);rt/=np.linalg.norm(rt);up=np.cross(mu,rt)
   center=r+np.array([0.,0.,-41.])
   Q=np.array([rt,up,mu]).T
   ij=np.cumsum([0]+[len(x)for x in X]);tri=np.vstack([f+i for f,i in zip(face,ij)])
   y=(np.vstack(X)-center)@Q
   mat=np.repeat(np.arange(3),[len(f)for f in face]).astype('i');mat[hit]=3
   path=v/'sectiondata';path.mkdir(exist_ok=True)
   np.savez(path/(tag+str(t)+'.npz'),x=y.astype('f'),f=tri.astype('i'),material=mat)
   if t%12==0:print(tag,t,stats,flush=True)
save('section',metrics)
