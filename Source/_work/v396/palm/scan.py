import numpy as np,bpy
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).parent
U=np.array([0.,0.,1.])
def ray(H,t,n,d):
 return np.array([d-z if (z:=t.ray_cast(r,tuple(-n),2*d)[3]) is not None else -999 for r in (H+d*n).tolist()])
for f in [805,843,896,915,920,925,930,940,950,960,975,990,1000,1015,1030,1045,1055,1060,1065,1070,1075,1079,1081,1084,1088,1090,1114,1140]:
 d=np.load(p/f'x{f}.npz');X=np.vstack([d[str(i)]for i in range(2,7)]);T=[d['f'+str(i)]+sum(len(d[str(j)])for j in range(2,i))for i in range(2,7)];leg,cloth=[BVHTree.FromPolygons(X.tolist(),np.vstack(t).tolist(),all_triangles=True)for t in (T[:2],T[2:])]
 A=d['Thigh.L'][:3,3]-d['Thigh.R'][:3,3];A[2]=0.;A/=np.linalg.norm(A);F=np.cross(A,U)
 for i,h in enumerate('LR'):
  W=d['Wrist.'+h][:3,3]*1000;R=d['Wrist.'+h][:3,:3];H=d[str(i)][::15];Q=(H-W)@R; side=A*(1-i*2)
  Y=W-1000*(d['Thigh.L'][:3,3]+d['Thigh.R'][:3,3])/2
  D=np.array([Y@side,Y@F,Y@U,1000*d['Thigh.L'][2,3]]).round().astype(int).tolist()
  n=side+.45*F;n/=np.linalg.norm(n)
  if f in [950,960,975,990,1000,1015,1030,1045]:
   print(f,h,D,'leg+up',round(max(ray(H,leg,U,138))),'gaps',*[round(-max(ray(H[mask],cloth,U,92)))for mask in [(Q[:,1]>4)&(Q[:,1]<32),(Q[:,1]>32)&(Q[:,1]<72)&(Q[:,2]>-22),(Q[:,1]>72)&(Q[:,2]>-25),(Q[:,1]>32)&(Q[:,2]<-25)]],flush=True)
  else:
   print(f,h,D,'skin',*[round(max(ray(H,leg,z,162)))for z in (side,F,n)],'cloth',*[round(max(ray(H,cloth,z,160)))for z in (side,F,n)],flush=True)

