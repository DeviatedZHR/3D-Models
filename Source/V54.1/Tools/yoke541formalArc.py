from pathlib import Path
import numpy as np,sys,json
from scipy.interpolate import interp1d
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.14/Tools'))
from tailor14 import loops,L
out={'sha256':json.loads((R/'Audit/yoke541formal.json').read_text())['sha256'],'method':'Supplementary local turn, not the per-edge test. At every 0.25 mm of 3D rim arc length, compare tangent chords from -2 mm to 0 and 0 to 2 mm. Angles in degrees. No threshold. F037 and F171.'}
for name,path in [('A1',T/'A1_dress.npz'),('B1',T/'yoke541formal_dress.npz')]:
 pack=np.load(path); P=pack['p'];F=pack['f']
 out[name]=[]
 for j in [37,171]:
  for q in loops(F):
   if len(q)<140:continue
   V=P[j,q].astype(float)
   VV=np.vstack([V,V[:1]]);dt=np.r_[0.,np.cumsum(L(np.diff(VV,axis=0)))];M=dt[-1]
   g=interp1d(dt,VV,axis=0)
   ar=np.arange(0,M,.25)
   v=g(ar);u=g((ar-2.)%M);w0=g((ar+2.)%M)
   dl=v-u;dh=w0-v;aa=np.degrees(np.arccos(np.clip((dl*dh).sum(-1)/L(dl)/L(dh),-1,1)))
   n=np.argmax(aa)
   out[name].append(dict(f=j,count=len(q),peak=float(aa[n]),p95=float(np.percentile(aa,95)),peak_xyz_mm=v[n].tolist()))
(R/'Audit/yoke541formalArc.json').write_text(json.dumps(out,indent=1))
