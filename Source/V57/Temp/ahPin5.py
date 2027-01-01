from pathlib import Path
exec(Path(__file__).with_name('ahSim.py').read_text('utf8').split('if __name__')[0].replace('ahB.npz','ahT5.npz'))
frames=[2636,2638,2640,2642,2690,2693,2696,2740,2741,2742,1772,1806]
def test(group):
 cases=[]
 k='0940'
 ii,jj=data[k+'i'],data[k+'j']
 O=jj[np.isin(ii,group)]
 L=tri[k][np.isin(tri[k],group).any(1)]
 Q=tri[d][np.isin(tri[d],O).any(1)]
 for f in frames:
  v=get(f)
  sel=np.linalg.norm(v[k]-v[k][group].mean(0),axis=1)<30
  sel2=np.linalg.norm(v[d]-v[k][group].mean(0),axis=1)<30
  u=tri[k][sel[tri[k]].any(1)]
  w=tri[d][sel2[tri[d]].any(1)]
  p=v[k][u];r=v[d][w]
  cases.append((p,r,np.isin(u,group),np.isin(w,O),np.arange(u.size).reshape(-1,3).tolist(),np.arange(w.size).reshape(-1,3).tolist()))
 def run(z):
  for p,r,sm,wm,ut,wt in cases:
   x=p+sm[:,:,None]*z;y=r+wm[:,:,None]*z
   h=BV.FromPolygons(x.reshape(-1,3).tolist(),ut,all_triangles=True).overlap(BV.FromPolygons(y.reshape(-1,3).tolist(),wt,all_triangles=True))
   if h:
    i,j=np.array(h).T
    if np.any(np.linalg.norm(x[i,:,None]-y[j,None],axis=-1).min((1,2))>.001):return False
  return True
 Q=np.mgrid[-5:6,-5:6,-5:6].reshape((3,-1)).T*.25
 end=[]
 for z in Q[np.argsort(np.linalg.norm(Q,axis=1))]:
  if run(z) and all(run(z+r)for r in np.concatenate([np.eye(3),-np.eye(3)])*.10):
   end.append(z.tolist())
   if len(end)>=4:break
 print('best',group,end,flush=True)
for g in [[80,81],[81],[80],[79,80,81,82]]:test(g)
