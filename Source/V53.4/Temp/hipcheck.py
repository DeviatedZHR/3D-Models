import numpy as np,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'Tools'))
import hips
import shell
q=shell.q.copy();G=shell.G.copy()
def summary():
 add,f=hips.patch(q,G)
 assert np.array_equal(q,shell.q)
 assert np.array_equal(G,shell.G)
 p=np.vstack((q,add));g,idx,mp=shell.weld(p,np.vstack((G,f)))
 print("size",add.shape,f.shape,add.min(0),add.max(0),len(idx),len(np.unique(f)))
 e,n,E=shell.edges(g)
 refs=hips._rims(q,hips._weld(q,G))
 print("boundary",len(e),"nonmanifold",len(n),"loops",len(shell.loops(g)),"rim edges remaining",[np.isin(e,v).sum() for v in refs.values()])
 norm=shell.lens
 t=p[f];a=t[:,1]-t[:,0];b=t[:,2]-t[:,0]
 areas=norm(np.cross(a,b))*.5;length=norm(t-np.roll(t,-1,axis=1))
 quality=4*np.sqrt(3)*areas/(length**2).sum(1)
 def show(label,x):print(label,np.percentile(x,[0,5,50,95,99,100]).round(3))
 show("area mm2",areas);show("length mm",length);show("quality",quality)
 vals=np.concatenate([g[:,[i,(i+1)%3]] for i in range(3)])
 edges={tuple(v):j%len(g) for j,v in enumerate(vals)}
 print("inconsistent",len(vals)-len(edges))
 P=p[g];N=shell.unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
 D=[(u,w,i,edges.get((w,u))) for (u,w),i in edges.items() if i>=len(G) and edges.get((w,u),len(g))<i]
 V=np.array(D)
 di=np.rad2deg(np.arccos(np.clip((N[V[:,2]]*N[V[:,3]]).sum(1),-1,1)))
 seam=V[:,3]<len(G);high=p[V[:,0],2]>990
 for name,sel in [('waist',seam&high),('legs',seam&~high),('all seams',seam),('inside',~seam)]:
  show('normal '+name,di[sel])
  for j in np.argsort(di*sel)[-4:]:
   u,w,i,k=V[j];print('j',round(di[j],1),u,w,p[u].round(1),p[w].round(1))
 np.savez(root/'Temp/hip.npz',v=p,f=g,k=len(G))
 if 'o3d' in sys.argv:
  import open3d as o
  m=o.geometry.TriangleMesh(o.utility.Vector3dVector(p),o.utility.Vector3iVector(g))
  intr=np.asarray(m.get_self_intersecting_triangles()).reshape(-1,2)
  print("intersection",len(intr),'with new mesh',len(intr[(intr>=len(G)).any(1)]))
  print(intr[(intr>=len(G)).any(1)][:10])
if __name__=='__main__':summary()
