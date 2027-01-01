import bpy,numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;b=p.parents[1]/'v35';D=np.load(b/'final.npz');N=json.loads((b/'final.json').read_text('utf8'))['names'];C=N[2];S=N[1][4]
def tree(n,P=None):return BVHTree.FromPolygons((D[n]if P is None else P).tolist(),D[n+'_F'].tolist(),all_triangles=True)
def ray(t,a,z):
 r=t.ray_cast((0,10,z),(np.sin(a),-np.cos(a),0),280)
 return r[3] if r[0]!=None else 500.
def data(V={}):
 names=[S]+[C[i]for i in (3,4,5,6,10,11,12)]
 ts=[tree(n,V.get(n)) for n in names]
 A=np.arange(112)*np.pi/56;Z=np.arange(1204.,1426.,2.)
 R=np.array([[[ray(t,a,z)for a in A]for z in Z]for t in ts]);np.savez(p/'slices.npz',R=R,Z=Z,A=A)
 for z in [1220,1260,1290,1312,1330,1352,1364,1370,1378,1384,1392,1402,1410,1416]:
  row=R[:,np.where(Z==z)[0][0],:57:4].round().astype(int)
  print(z,*[' '.join(str(i)for i in r) for r in [row[0],row[-1],row[1:].min(0)]],sep='\n')
if __name__=='__main__':data()
