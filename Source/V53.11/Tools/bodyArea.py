from pathlib import Path
import sys,json,numpy as np
sys.path.insert(0,'V53.5/Tools')
import kit535 as k
s=np.load('V53.10/Temp/X1.npy',mmap_mode='r')
w=s[:,94683:94683+12003].astype(float)
u=s[:,94683+12003:].astype(float)
t=k.T
x,y,z=w[0].T
d=np.load('V53.10/Temp/poseX.npz')
J=d['joints'].astype(float)
a,b,c=J[160,19:22]
unit=lambda v:v/np.linalg.norm(v)
fold=lambda G:np.stack(([1,0,0],unit(unit(G[0]-G[1])+unit(G[2]-G[1])),unit(unit(G[0]-G[1])-unit(G[2]-G[1]))),axis=1)
axes=lambda f:(w[f]-J[f,20])@fold(J[f,19:22])

y1=np.load('V53.11/Temp/bodyTestf.npz')
sf=np.load('V53.5/Temp/shorts.npz')['f']
body=np.array([y1['b'+str(f)]for f in range(172)])
shorts=np.array([y1['s'+str(f)]for f in range(172)])
def normals(p,t):
 a,b,c=p[:,t].transpose(2,0,1,3)
 q=np.cross(b-a,c-a)
 l=np.linalg.norm(q,axis=2)
 return q/(1e-6+l[:,:,None]),l
out=dict(note='Area change for triangles with F000 area > 0.5 mm^2. Temporal minimum and maximum area ratio per triangle, then 0/1/5 and 95/99/100 percentiles across triangles. Minimum normal dot = minimum cosine between corresponding same-frame Y0 and Y1 normals, not absolute proof against inversion. Frame range F000..171. Knee rest Z420..710, seat Z725..975 mm, safety shorts full mesh.')
def report(name,a,b,t):
 n0,m0=normals(a,t);n1,m1=normals(b,t)
 d=(n0*n1).sum(2)
 ok=(m0[0]>1)
 row=out[name]=dict(triangles=int(ok.sum()),minDot=float(d[:,ok].min()),reversed_relative=int(np.sum(d[:,ok]<0)))
 for i,m in enumerate([m0,m1]):
  rate=m[:,ok]/(1.e-6+m0[0,ok]);f,e=np.unravel_index(np.argmin(rate),rate.shape)
  row['Y'+str(i)]=dict(frame_min=int(f),triangle=t[ok][e].tolist(),rest_center=a[0,t[ok][e]].mean(0).tolist(),min_0_1_5=np.percentile(rate.min(0),[0,1,5]).tolist(),max_95_99_100=np.percentile(rate.max(0),[95,99,100]).tolist())
report('knee',w,body,t[(z[t].min(1)>420)&(z[t].max(1)<710)])
report('seat',w,body,t[(z[t].min(1)>725)&(z[t].max(1)<975)])
report('short',u,shorts,sf)

Path('V53.11/Audit/bodyArea.json').write_text(json.dumps(out,indent=1,allow_nan=False),'utf8')
