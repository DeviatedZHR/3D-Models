"""V52 custom tailoring. Coordinates in mm until export. Original mesh order and UV split vertices remain intact."""
from pathlib import Path
import numpy as np, hashlib, json
D=Path(__file__).resolve().parent;root=D.parents[1]
baseline=root/'V51.2/Temp/fit-E2.npz'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(baseline)=='e1e495a54f655f61b70ea72c02558e3acb3f3d5e05a374f0316fd38491ff8dc8'
with np.load(baseline) as ar:P={int(k[-4:]):ar[k].astype(float)*1000 for k in ar.files}
with np.load(root/'V51.1/Temp/tri.npz') as ar:F={int(k):ar[k]for k in ar.files if k.isnumeric()}
def sm(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def dress(p,i):
 x,y,z=p.T;s=np.sign(x);t=np.arctan2(x,-y-20);a=abs(t);r=np.hypot(x,y+20)
 turn=sm(z,1224,1094)*sm(a,1.48,.34)*sm(abs(x),0,30)
 hem=sm(z,1035,853);front=sm(a,1.45,.58);back=sm(a,1.48,2.70)
 # Angular opening eases out to the side, keeping the outer width and shoulder seam unchanged.
 stretch=turn*(10+9*hem) if i==940 else 0*t
 dr=stretch*.24
 # Roll the surface into flutes on either side of the front panel. No lateral scaling of the torso.
 wave=np.sin(14*t+.26*np.sin(4*t)+.25*hem)+.30*np.sin(28*t+.15)
 ease=sm(z,1013,844)*sm(a,.08,.43)*np.maximum(sm(a,1.65,2.30),sm(a,1.14,.76))
 dr+=ease*(2.95+1.3*front)*wave
 dz=0*t
 if i==940:
  dz=hem*(24*front-33*back+4.1*np.cos(6*t+.3))
  dr+=hem*(2.2*front+4*back)+2.5*sm(z,1000,890)
 elif i==944:dz=0*t;dr=0*t
 elif i==946:
  dz=0*t;dr*=sm(a,1.16,.94)
  dr+=sm(z,946,820)*sm(a,.9,.18)*(1.8*np.cos(20*t)+.62*np.sin(40*t))
 elif i==951:dz=0*t;dr=0*t
 tt=t+s*stretch/r
 v=np.stack([(r+dr)*np.sin(tt),-(r+dr)*np.cos(tt)-20,z+dz],axis=1)
 v[z>=1224]=p[z>=1224]
 return v
def fix_tip():
 # Restore the free tip of the last strand with a least-squares fit to its original assembly.
 with np.load(root/'V51/Temp/fit-B.npz') as b:
  ids=[i for i in P if 727<=i<=842]
  A=np.vstack([b[f'Game_{i:04d}']*1000 for i in ids])
  B=np.vstack([P[i]for i in ids])
  T=np.linalg.lstsq(np.c_[A,np.ones(len(A))],B,rcond=None)[0]
  assert abs(np.c_[A,np.ones(len(A))]@T-B).max()<.001
  return np.c_[b['Game_0843']*1000,np.ones(len(P[843]))]@T
def make():
 q={i:x.copy()for i,x in P.items()}
 for i in (940,944,946,951):q[i]=dress(P[i],i)
 q[843]=fix_tip()
 for i,s in [(935,1),(936,-1)]:
  x,y,z=P[i].T
  q[i]+=np.array([-.95*s,-1.65,-1.25])[None,:]*sm(abs(x),410,365)[:,None]*sm(y,41,16)[:,None]
 q[952]+=np.array([-1.,-3.8,0])
 x,y,z=P[953].T
 t=np.arctan2(x,-y-20)
 delta=12.7*sm(z,956,1041)-5.7*sm(z,1060,1110)+4.55*sm(z,1155,1194)
 q[953]+=np.column_stack([np.sin(t)*delta,-np.cos(t)*delta,np.zeros_like(t)])
 # Tailored tuck on waist chain. Re-seat the two independent belt eyelets against the coat.
 x,y,z=q[953].T
 idx=np.arange(len(x))
 lift=(4.25*sm(z,1049,1072)+3.95*sm(z,1070,1090)+10.85*sm(z,1086,1112))*sm(y,-36,5)
 x[idx<4934]+=lift[idx<4934]
 y[:4934]+=9.95*sm(z[:4934],1078,1104)*sm(y[:4934],-6,14)
 x[4934:5093]+=5.05
 x[5295:5440]+=5.50
 return q
if __name__=='__main__':
 q=make()
 data={f'Game_{i:04d}':(p*.001).astype('<f4') for i,p in q.items()}
 assert len(data)==128
 br=np.load(root/'V50.1/Blender/bridge.npz')
 assert all(np.array_equal(q[i][j],q[m][n])for i,j,m,n in br['joined'])
 for a in [974,975]:assert all(np.array_equal(q[a][j],q[m][n])for j,m,n in br['anchors'+str(a)])
 for i in P:
  if np.array_equal(q[i],P[i]):continue
  f=F[i]
  def area(r):a,b,c=r[f].transpose(1,0,2);return np.cross(b-a,c-a)
  a,b=area(P[i]),area(q[i]);sel=np.sum(a*b,axis=1)<0
  if np.any(sel):print('turned',i,int(sel.sum()),np.linalg.norm(a[sel],axis=1).max())
 np.savez_compressed(D/'fit-V52.npz',**data)
 print('fitted',sha(D/'fit-V52.npz'))

