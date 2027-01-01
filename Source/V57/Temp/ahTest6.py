from pathlib import Path
exec(Path(__file__).with_name('ahSim.py').read_text('utf8').split('if __name__')[0])
def test(v):
 q={}
 for k,sign,i,j in [('0938',1.,442,112),('0939',-1.,307,769)]:
  amp=smooth((rest[k][:,2]-1228.)/17.)*smooth((176.-abs(rest[k][:,0]))/36.)*smooth((1355.-rest[k][:,2])/24.)*smooth((43.-rest[k][:,1])/26.)
  w=q[k]=smooth(((v[k][i,1]-v[k][j,1])+2)/(-42))*smooth((v[k][i,2]-v[k][j,2]-40)/-43.)
  axis=sign*(v[k][34 if sign>0 else 806,0]-v[k][j,0])
  small=w*smooth((axis-22)/15.)
  w=q[k]=w*smooth((axis-30)/19. if sign==1 else (axis-49)/20.)
  dis=(5.,-1.75,0.) if sign==1 else (-4.,-2.,0.)
  v[k]+=amp[:,None]*np.array(dis)[None,:]*w
 v['0939'][[750,751,755]]+=np.array([-.65,0.,0])*small
 h=v['0940'];ii=np.array([3,5,8,2169,2170]);jj=np.array([20,22,24,73,76])
 h[ii]=v['0943'][jj]
 h[[2249,2252]]+=np.array([-.8,-.65,0.])*q['0938']
 h[[123,126]]+=np.array([1.25,0.,0.])*q['0939']
 h[[169]]+=np.array([-1.2,1.2,0.])*q['0939']
 return q
data.update(dict(np.load(out/'ahpost.npz')))
for f in list(range(1316,1427,4))+list(range(1619,1730,4))+list(range(1730,1891,6))+[354]+list(range(0,180,2))+[359,400,444,540,572,760,863,900,1158,1166,1200,1220,1250,1280,1311,1412,1470,1522,1605,1619,1688,1738,1772,1806,1881,1920,2003,2013,2045,2155,2288,2318]:
 v=get(f);q=test(v);c=contacts(v,extra=True)
 if c:
  print(f,q,c);contacts(v,verbose=True)
  for k in a[:2]:
   for l in ['0937','0972']:
    if k+l in c:
     m,n=[BV.FromPolygons(v[j].tolist(),tri[j].tolist(),all_triangles=True)for j in [k,l]]
     uv=np.unique(tri[k][np.array(m.overlap(n))[:,0]])
     print(k,l,uv[:16],rest[k][uv].min(0).round(1),rest[k][uv].max(0).round(1))

 v0=get(f)['0939'];v1=v['0939'];t=tri['0939']
 def normal(v):return np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
 n,m=normal(v0),normal(v1)
 I=(n*m).sum(1)<0
 if I.any():print(f,'invert',t[I])