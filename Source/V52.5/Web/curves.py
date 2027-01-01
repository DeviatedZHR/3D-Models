"""Vector projection from the evaluated scene. Source photo and renders are not changed."""
from pathlib import Path
import numpy as np,cv2,numba,json
D=Path(__file__).resolve().parents[1]
layers=np.load(D/'Temp/planes.npz')
@numba.njit
def project(pts,zbuf,label,val):
 for t in pts:
  ax,ay,az=t[0]
  u,v,w=t[1]-t[0];h,k,l=t[2]-t[0]
  det=u*k-h*v
  if abs(det)<1.e-9:continue
  for y in range(max(0,int(ay+min(0.,v,k))),min(1050,1+int(ay+max(0.,v,k)))):
   for x in range(max(0,int(ax+min(0.,u,h))),min(1140,1+int(ax+max(0.,u,h)))):
    i=((x+.5-ax)*k-(y+.5-ay)*h)/det
    j=((y+.5-ay)*u-(x+.5-ax)*v)/det
    if i>=0 and j>=0 and i+j<=1:
     z=az+i*w+j*l
     if z<zbuf[y,x]:zbuf[y,x]=z;label[y,x]=val
lines={};info={}
for name in ['H0','H2','H21']:
 label=np.zeros((1050,1140),np.uint8);zbuf=np.full(label.shape,10.)
 for key in layers.files:
  if key.split('_')[0]!='R'+name:continue
  project(layers[key],zbuf,label,int(key.split('_')[1]in ['0957','0969','0970','Metal']))
 rings=cv2.findContours(label,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)[0]
 path=''
 for c in rings:
  if abs(cv2.contourArea(c))<70:continue
  a=cv2.approxPolyDP(c,.92,True)
  path+='M'+' '.join('%d,%d'%(x,y)for x,y in a[:,0,:])+'Z'
 lines[name]=path
 yy,xx=np.nonzero(label)
 info[name]={}
 for landmark,ix,rx,ry in [('top',yy.argmin(),361,61),('left',np.where(yy<580,xx,2000).argmin(),78,324),('right',np.where(yy<580,xx,-1).argmax(),686,261)]:
  pos=np.array([xx[ix]+.5,yy[ix]+.5])/3
  info[name][landmark]=dict(reference_px=[rx/2,ry/2],mesh_px=np.round(pos,2).tolist(),offset_px=round(float(np.linalg.norm(pos-[rx/2,ry/2])),2))
print(info)
(D/'Audit/projection.json').write_text(json.dumps(dict(frame_s=5.483346,crop_xywh=[311,1186,380,350],camera='Orthographic 195.5 mm, pitch 20.5 deg, in-plane -5.87 deg. Derived with the reference, not independent validation.',landmarks=info,svg=lines),indent=1),'utf8')

