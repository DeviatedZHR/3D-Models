"""Static measurements in the E2 world frame. All profile lengths are in mm.
Run after tailor.py and check.py. This reports base garment panels, not additional trims.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from scipy.spatial import cKDTree
sys.dont_write_bytecode=True
from tailor import P,F,root,D,sha,baseline
sys.path.insert(0,str(root/'V51.1/Tools'))
from cross import section,ray
with np.load(D/'fit-V52.npz')as f:V={int(k[-4:]):f[k].astype(float)*1000 for k in f.files}
check=json.loads((D/'static-geometry.json').read_bytes())
assert all(check['variants'][key]['source_sha256']==sha(p)for key,p in [('E2',baseline),('V52',D/'fit-V52.npz')])
changed=sorted(i for i in P if not np.array_equal(P[i],V[i]))
assert changed==[843,935,936,940,946,952,953]
obs={'changed':changed,'unchanged':len(P)-len(changed),'units':'millimetres','E2':{},'V52':{},
'definition':'Outer front opening at height z = distance between nearest left and right intersections of mesh 0940 with plane z at y < -60. Outer width = full x range of 0940 at same height. Front hem is minimum z within abs(atan2(x,-y-20)) < 1.12 rad. Back hem takes the same angle > 2.5. Tip distance is nearest vertex of a different positive-side ribbon component, not welding or a complete surface gap. Face area ratios exclude E2 double area <=0.001 mm². All measurements before attaching separate V52 trims.'}
ids=[i for i in P if 727<=i<=842]
def mm(a):return round(float(a),4)
for key,S in [('E2',P),('V52',V)]:
 o=obs[key];sub=check['variants'][key];o['sha256']=sub['source_sha256']
 v,i=min((cKDTree(S[i]).query(S[843])[0].min(),i)for i in ids)
 o['tip_0843']=dict(nearest=i,vertex_gap=mm(v))
 o['sections']={}
 for z in [1190.,1159.32,1100.,1060.,1010.,970.,925.,880.]:
  c=section(S,940,z);w=c.reshape(-1,2);w=w[w[:,1]<-60]
  span=mm(w[w[:,0]>0,0].min()-w[w[:,0]<0,0].max())
  r=o['sections'][str(z)]={'width':mm(np.ptp(c[:,:,0])),'opening':span}
  for angle,label in [(90,'side'),(180,'back')]:
   rt={str(i):ray(section(S,i,z),angle)[:1].tolist() for i in [972,975,946,944,940]}
   r[label]=rt
 x,y,z=S[940].T;a=abs(np.arctan2(x,-y-20))
 o['hem']=dict(front=mm(z[a<1.12].min()),back=mm(z[a>2.5].min()),inner_dress_min=mm(S[946][:,2].min()))
 o['static_pairs_subset']={k:sub['supplemental'].get(k,0)for k in ('0935-0972','0936-0972','0940-0952','0946-0952','0940-0953','0953-0953')}
 o['total_contacts_per_scope']=sub['totals']
 o['seam_error_max_mm']=max(x['max_mm']for x in sub['seam'].values())
obs['area_ratio_vs_E2_0_1_50_99_100pct']={}
for i in changed:
 f=F[i]
 def area(p):
  a,b,c=p[f].transpose(1,0,2);return np.linalg.norm(np.cross(b-a,c-a),axis=1)
 a=area(P[i]);b=area(V[i]);obs['area_ratio_vs_E2_0_1_50_99_100pct'][i]=np.percentile(b[a>1.e-3]/a[a>1.e-3],[0,1,50,99,100]).round(5).tolist()
assert abs(obs['E2']['sections']['1159.32']['width']-obs['V52']['sections']['1159.32']['width'])<.01
assert not any(v for i,v in check['variants']['V52']['core'].items())
assert not check['variants']['V52']['totals']['new_object_pairs']
(D/'profile.json').write_text(json.dumps(obs,indent=1),'utf8')
for k in ('E2','V52'):print(k,obs[k]['hem'],obs[k]['sections']['1159.32'],obs[k]['sections']['1100.0'])

