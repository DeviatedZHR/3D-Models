"""Exact dorsal section metrics from the evaluated meshes at F000, in millimetres."""
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
Z=np.arange(1050,1316,5)
X=np.arange(-60,61,10)

def section(v,f):
    # Intersect each +Y ray with the full skin surface. Keep the rear exterior, never span gaps.
    t=v[f].astype('d')
    use=(t[:,:,2].max(1)>=min(Z)) & (t[:,:,2].min(1)<=max(Z)) & (t[:,:,0].min(1)<=max(X)) & (t[:,:,0].max(1)>=min(X))
    t=t[use];a,b,c=t.transpose((1,0,2))
    b=b-a;c=c-a
    det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    good=abs(det)>1.e-7
    a=a[good];b=b[good];c=c[good];det=det[good]
    h=np.full((len(Z),len(X)),np.nan)
    for iz,z in enumerate(Z):
        dz=z-a[:,2]
        for ix,x in enumerate(X):
            dx=x-a[:,0]
            u=(dx*c[:,2]-dz*c[:,0])/det;w=(b[:,0]*dz-b[:,2]*dx)/det
            val=a[:,1]+u*b[:,1]+w*c[:,1]
            ok=(u>=-1.e-5)&(w>=-1.e-5)&(u+w<=1.00001)&(val>0.)
            if ok.any():h[iz,ix]=val[ok].max()
    return h

def rounded(number):
    return round(float(number),5) if np.isfinite(number) else None

def measure(key):
    ref=key in ('X','D')
    src=ROOT/'Temp'/f'{"refs" if ref else ""}{key}.npz'
    with np.load(src) as d:
        v=d['v'][d['frames'].tolist().index(0)]
        skin=d['part']==9 if ref else d['ids'][d['part']]=='0972'
        f=d['f'];f=f[skin[f].all(1)]
    h=section(v,f)
    centre=X.tolist().index(0)
    def delta(z,x):
        row=h[Z.tolist().index(z)]
        return rounded(row[X.tolist().index(x)]-row[centre])
    # Evaluate changes in slope at the indicated heights, with a point on each side.
    angle=np.abs(np.diff(np.degrees(np.arctan(np.diff(h[:,centre])/5.))))
    focus=(Z[1:-1]>=1110)&(Z[1:-1]<=1190)
    peak=rounded(np.max(angle[focus]))
    return dict(source=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                z1120_x20_x0=delta(1120,20),z1270_x40_x0=delta(1270,40),
                z1120_neg20_x0=delta(1120,-20),z1270_neg40_x0=delta(1270,-40),
                midline_peak_deg=peak,
                rear_y_mm=[[rounded(x) for x in row] for row in h])

def main():
    keys=['S0','S1','X']
    if (ROOT/'Temp/refsD.npz').exists():keys.append('D')
    rec=dict(frame=0,units='mm',method='Largest positive Y intercept on a skin triangle at fixed X and Z. Missing cuts are null. Depth differences are Y(X) minus Y(0). Angles compare adjacent 5 mm X=0 back segments at Z1110..1190 inclusive. The angle is null when a required sample is missing.',
             x_mm=X.tolist(),z_mm=Z.tolist(),models={k:measure(k) for k in keys})
    for k,m in rec['models'].items():
        print(k,m['z1120_x20_x0'],m['z1270_x40_x0'],m['midline_peak_deg'])
        if k in ('S0','S1'):
            assert all(m[a] is not None for a in ('z1120_x20_x0','z1270_x40_x0','midline_peak_deg')),k
    (ROOT/'Audit/backstats533.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2,allow_nan=False),'utf8')

if __name__=='__main__':main()
