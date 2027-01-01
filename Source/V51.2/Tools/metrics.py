"""Absolute section heights and orthographic alpha profiles. No image edits."""
from pathlib import Path
from PIL import Image
import json,numpy as np,hashlib
D=Path(__file__).resolve().parents[1];a=D/'Audit';prev=D.parent/'V51.1'
read=lambda p:json.loads(p.read_bytes())
data=read(a/'design.json');refs=read(D.parent/'V51/Audit/refs.json')
tri=np.load(prev/'Temp/tri.npz')
post=read(a/'static-geometry.json')
assert post['complete']
def summary(x):
 s,h,k,b=x
 return dict(shoulder=s,hip=h,knee=k,ankle=b,torso=s-h,leg=h-b,pct=100*(h-b)/(s-b))
def sample(p,i):
 # Exact width at every height at which a limiting triangle can change; refine between them to .02 mm.
 t=p[tri[str(i).zfill(4)]]
 ok=(t[:,:,2].max(1)>1110)&(t[:,:,2].min(1)<1200)
 if i==972:ok&=np.max(abs(t[:,:,0]),axis=1)<153
 x=t[ok];z=x[:,:,2];xr=x[:,:,0]
 def width(h):
  y=z-h;b=np.roll(y,1,axis=1);r=np.roll(xr,1,axis=1);q=(y<=0)!=(b<=0)
  return np.ptp(xr[q]-y[q]*(xr[q]-r[q])/(y[q]-b[q]))
 wid,h=min((width(h),h) for h in np.arange(1110,1200,1.))
 wid,h=min((width(hh),hh) for hh in np.arange(h-1,h+1,.02))
 return dict(z=round(float(h),2),width=round(float(wid),2))
r={}
for tag,key in [('M','D'),('X','X')]:
 v=refs[key]['anchors_mm']
 r[tag]=summary([v[n][2] for n in ['左腕','左足','左ひざ','左足首']])
alpha=np.asarray(Image.open(D/'Review/coat-0.webp').getchannel('A'))>127
tracks=list(data)
for k,row in zip(tracks,np.hsplit(alpha,4)):
 d=data[k];st=post['variants'][k]
 assert d['sha256']==st['source_sha256']
 assert not any(st['core'].values()) and not st['totals']['body_self'] and not st['totals']['new_object_pairs']
 assert not d['turned_faces_and_max_original_mm2']
 with np.load(D/'Temp'/f'fit-{k}.npz') as f:
  pts={i:f['Game_%04d'%i].astype(float)*1000 for i in [972,940,944,946,975]}
 m=r[k]=summary(d['landmarks_mm'])
 m.update(shift=d['hip_down'],drop=d['coat_waist_down'],body=sample(pts[972],972),coat=sample(pts[940],940))
 def w(j):return int(np.argmin(row[j,408:])+np.argmin(row[j,407::-1]))
 m['px'],m['pixel_row']=min((w(j),j) for j in range(361,410))
 m['low_px']=round(float(np.mean([w(j)for j in range(400,419)])),2)
 m['hem_min_z']=[round(float(pts[i][:,2].min()),4) for i in (940,944,946)]
 m['bodice_height']=m['shoulder']-m['coat']['z']
 assert abs(r['D1']['coat']['z']-m['coat']['z']-m['drop'])<.2
 assert m['hem_min_z']==r['D1']['hem_min_z']
 print(k,round(m['pct'],3),m['coat'],m['body'],m['low_px'],m['hem_min_z'])
(a/'sections.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),'utf8')

