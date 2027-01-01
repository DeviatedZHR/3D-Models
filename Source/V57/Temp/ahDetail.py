from pathlib import Path
exec(Path(__file__).with_name('ahShift.py').read_text('utf8').rsplit('if __name__',1)[0])
for f in [126,130,134,140,142,150,152]:
 v=get(f);shift(v,(5,-1.5,0),(5,-1.5,0),1)
 print('frame',f)
 contacts(v,verbose=True)
 for k in a:
  tree=BV.FromPolygons(v[d].tolist(),tri[d].tolist(),all_triangles=True);h=BV.FromPolygons(v[k].tolist(),tri[k].tolist(),all_triangles=True).overlap(tree)
  if h:
   i,j=np.array(h).T;u,w=tri[k][i],tri[d][j]
   i=np.linalg.norm(v[k][u][:,:,None]-v[d][w][:,None],axis=-1).min((1,2))>.001;u,w=u[i],w[i]
   for j in np.unique(u):
    if j in data[k+'i']:continue
    p=v[k][j];r,n,idx,di=tree.find_nearest(tuple(p))
    print(' ',k,j,'diff',np.round(p-r,2),'n',np.round(n,2),'sd',round(np.dot(p-r,n),2))
