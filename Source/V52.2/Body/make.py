"""V52.2 E2 sculpt fields. Distances in mm, source and output arrays in metres."""
import sys,hashlib,json
import numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;root=D.parents[1]
source=root/'V52.1/Mapping/fit-E2.npz'
faces=root/'V51.1/Temp/tri.npz'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)=='e1e495a54f655f61b70ea72c02558e3acb3f3d5e05a374f0316fd38491ff8dc8'
Q=np.load(source)['Game_0972']
P=Q.astype(float)*1000;F=np.load(faces)['0972']
assert P.shape==(18319,3) and F.shape==(36634,3)
def gate(x,a,b):
 q=np.clip((x-a)/(b-a),0.,1.)
 return q*q*(3.-2.*q)
def bell(t):return np.exp(-t*t)
def warp(points,variant):
 if variant=='F1':return points.copy()
 assert variant in ('F2','F3')
 x,y,z=points.T;u=np.abs(x)
 level=variant=='F3'
 # A paired, broad forebody field matching the fitted chest of panel 0940.
 # The support ends below the upper opening of the blue garment at the 0943 seam.
 amp=14.2 if level else 9.4
 zc=1257.-.055*(u-38.)
 t=z-zc
 frontal=bell(t/np.where(t>0.,42.,46.))*gate(z,1174.,1204.)*gate(z,1310.,1277.)
 section=.48*bell(u/83.)+.59*(bell((x-46.)/35.)+bell((x+46.)/35.))
 field=amp*section*frontal*gate(y,-20.,-77.)*gate(u,108.,80.)
 dx=field*(.31*gate(u,19.,73.))*np.sign(x)
 dy=-field
 dz=-.038*field*gate(z,1270.,1225.)
 # Soften central upper-back roundness while retaining both scapulae.
 back=gate(y,31.,68.)*gate(z,1200.,1282.)*gate(z,1375.,1330.)*gate(u,87.,64.)
 dy+=back*(-(5.5 if level else 4.4)*bell(u/29.)+.37*bell((u-48.)/18.))
 # Lift the shoulder cap into the turned-down fabric and round it into the neck and deltoid.
 t=u-107.
 cap=gate(z,1311.,1364.)*gate(z,1390.,1376.)*bell((y-7.)/42.)*gate(u,51.,88.)*gate(u,168.,131.)
 fill=cap*(5.0 if level else 3.7)
 dz+=fill;dx+=np.sign(x)*fill*.34*gate(u,92.,140.)
 dy+=fill*.31*np.tanh((y-9.)/19.)
 # Shape a low clavicular crest. The transverse coordinate follows the shoulder slope.
 path=-32.2+.453*(u-49.)
 v=.83*(y-path)+.55*(z-1370.)
 sv=gate(u,40.,59.)*gate(u,119.,93.)*gate(z,1345.,1367.)*gate(z,1387.,1376.)*gate(y,18.,-3.)
 ridge=sv*(2.15 if level else 1.75)*(bell(v/8.5)-.27*bell((v-11.)/10.)-.16*bell((v+12.)/10.))
 dy-=.42*ridge;dz+=.89*ridge
 return points+np.column_stack([dx,dy,dz])
def normal(v):
 a,b,c=v[F].transpose(1,0,2)
 return np.cross(b-a,c-a)
if __name__=='__main__':
 stats={}
 for name in ('F1','F2','F3'):
  a=(warp(P,name)*.001).astype(Q.dtype)
  if name=='F1':assert np.array_equal(a,Q)
  diff=np.any(Q!=a,axis=1)
  xyz=a.astype(float)*1000.;n,m=normal(P),normal(xyz)
  assert np.all(np.sum(m*n,axis=1)>0.)
  assert not diff[(P[:,2]<=1174.)|(P[:,2]>=1390.)|(abs(P[:,0])>=168.)].any()
  ratio=np.linalg.norm(m,axis=1)/np.linalg.norm(n,axis=1)
  theta=np.degrees(np.arccos(np.clip(np.sum(m*n,axis=1)/(np.linalg.norm(m,axis=1)*np.linalg.norm(n,axis=1)),-1.,1.)))
  dest=D/(name+'.npz')
  np.savez_compressed(dest,Game_0972=a)
  stats[name]=dict(sha256=sha(dest),moved=int(diff.sum()),min_area_ratio=float(ratio.min()),max_area_ratio=float(ratio.max()),max_angle_deg=float(theta.max()),min_delta=(xyz-P).min(0).tolist(),max_delta=(xyz-P).max(0).tolist(),source_sha256=sha(source))
  print(name,stats[name]) 
 (D/'geometry.json').write_text(json.dumps(stats,indent=2),'utf8')
