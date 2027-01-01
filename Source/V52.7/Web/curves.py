"""Vector projection from the evaluated scene. Source photo and renders are not changed."""
from pathlib import Path
import numpy as np,cv2,numba,json
D=Path(__file__).resolve().parents[1]
layers=np.load(D/'Temp/project.npz')
@numba.njit
def project(pts,zbuf,label,val):
 for t in pts:
  ax,ay,az=t[0]
  u,v,w=t[1]-t[0];h,k,l=t[2]-t[0]
  det=u*k-h*v
  if abs(det)<1.e-9:continue
  for y in range(max(0,int(ay+min(0.,v,k))),min(1140,1+int(ay+max(0.,v,k)))):
   for x in range(max(0,int(ax+min(0.,u,h))),min(1440,1+int(ax+max(0.,u,h)))):
    i=((x+.5-ax)*k-(y+.5-ay)*h)/det
    j=((y+.5-ay)*u-(x+.5-ax)*v)/det
    if i>=0 and j>=0 and i+j<=1:
     z=az+i*w+j*l
     if z<zbuf[y,x]:zbuf[y,x]=z;label[y,x]=val

import sys
stats=json.loads((D/'Temp/geom.json').read_bytes());lines={}
for k,v in stats.items():
 label=np.zeros((1140,1440),np.uint8);zbuf=np.full(label.shape,10.)
 for key in layers.files:
  if key.split('_')[0]!=k:continue
  project(layers[key],zbuf,label,int(key.split('_')[1]in ['0957','0969','0970','Metal','Seat','Pin']))
 rings=cv2.findContours(label,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)[0];path=''
 for c in rings:
  if abs(cv2.contourArea(c))<65:continue
  a=cv2.approxPolyDP(c,.91,True)
  path+='M'+' '.join('%d,%d'%(x,y)for x,y in a[:,0,:])+'Z'
 lines[k]=path
 v['area']=int(label.sum());v['ratio']=round(v['span_px']/v['lapel_px']*100,2)
 v['reserve']=round(v['white_field_px']/v['span_px']*100,2)
for k,v in stats.items():
 v['areaVsH0']=round(v['area']/stats['RH0']['area']*100,2)
 print(k,round(v['width'],2),v['ratio'],round(v['white_field_px'],2),v['reserve'],v['areaVsH0'])
out=D/('Temp/scale.json'if 'size'in sys.argv else 'Audit/projection.json')
out.write_text(json.dumps(dict(crop=[38,947,960,760],source=[1280,1707],timestamp=5.483346,original=dict(lapel=830,wings=305,tooth_y=1151,peak_y=1217),estimated_match=dict(scale=2.4,pitch=20.5,roll=-5.87,white_tooth_y_in_1440x1140=270),units='Lengths in source pixels except width in mm. Area measured in 1440x1140 render. Ratio and reserve in percent. In-plane angles from the full lapel. Manual white tooth landmark; not a calibrated physical measurement.',stats=stats,paths=lines),ensure_ascii=False,indent=1),'utf8')

