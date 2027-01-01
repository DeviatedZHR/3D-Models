from chestGeo import *
A=np.load(T/'hoodAnim.npz');P=A['0940'];D=A['Dress']
inc=np.array([254,259,270,271,272,273,274,275,277,279,281,284,313,317,318,319,320,251,255,248,253,257,258,266,268,276,280,301,312,322,321, 167,168,169,166,164,163,161,160,159,142,131,138,140,134,135,136,132,133,125,137,139,141,143,119,120,121,419,420,422,115])
core=[270,271,272,274,275,279,281,317,259,254,138,140,134,135,136,132,133,160,168,166,163]
def prep():
 import open3d as o
 def tri(v,f,pts):
  sc=o.t.geometry.RaycastingScene(nthreads=2);sc.add_triangles(np.ascontiguousarray(v,'f'),np.ascontiguousarray(f,'uint32'));r=sc.compute_closest_points(np.ascontiguousarray(pts,'f'),nthreads=2);q=r['points'].numpy();u=r['primitive_normals'].numpy()
  return q,u,r['primitive_ids'].numpy()
 q,n,k=tri(D[-1],d['Dressf'],p[inc])
 t=d['Dressf'][k]
 ns=np.tile(inc[:,None],(1,12))
 for j,i in enumerate(inc):
  h=adj(f,i)
  add=np.setdiff1d(f[np.isin(f,h).any(1)],np.r_[i,h])
  ns[j]=np.r_[h,add[np.argsort(norm(p[add]-p[i]))]][:12]
 # Per-pose shell tangent planes for clearance.
 ids=np.unique(f[np.isin(f,inc).any(1)]);ff=f[np.isin(f,inc).any(1)]
 vals=np.concatenate([P[:,inc],P[:,ff].mean(2)],1)
 Q=[];N=[]
 for j in range(172):
  a,b,i=tri(D[j],d['Dressf'],vals[j]);sgn=np.sign(((vals[j]-a)*b).sum(-1));b*=sgn[:,None]
  Q.append(a);N.append(b)
 np.savez(T/'chestInit.npz',ns=ns,idx=t,q=Q,n=N)
if __name__=='__main__':prep()
