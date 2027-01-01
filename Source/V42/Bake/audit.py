"""Measure UV coverage at texture pixel centers and compare *unmodified* web RGB data. No image processing.
python audit.py [--textures folder-containing-V41-inputs --check-sources]
"""
import json,hashlib,sys,collections,argparse
import numpy as np
from pathlib import Path
from PIL import Image
p=Path(__file__).resolve().parent
proj=p.parent;root=proj.parent
d=proj/'Site/assets'
parser=argparse.ArgumentParser()
parser.add_argument('--textures',type=Path,default=root/'V41/Project/Assets/Keystone/Source/Textures')
parser.add_argument('--check-sources',action='store_true')
opt=parser.parse_args()
data=np.load(p/'charts.npz')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def raster(tri,n):
 hits=np.zeros((n,n),np.uint16);nt=0;deg=0
 # UV origin lower left; test strict triangle interiors, excluding shared edges.
 for t in tri[:,:,:2]*n:
  a,b,c=t;v=b-a;w=c-a;det=float(v[0]*w[1]-v[1]*w[0])
  if abs(det)<=1e-10:deg+=1;continue
  x0,y0=np.maximum(np.ceil(t.min(0)-.5).astype(int),0);x1,y1=np.minimum(np.floor(t.max(0)-.5).astype(int)+1,n)
  if x0>=x1 or y0>=y1:continue
  X=np.arange(x0,x1)[None,:]+.5-a[0];Y=np.arange(y0,y1)[:,None]+.5-a[1]
  u=(w[1]*X-w[0]*Y)/det;z=(v[0]*Y-v[1]*X)/det
  valid=(u>1e-8)&(z>1e-8)&((u+z)<1-1e-8)
  hits[y0:y1,x0:x1]+=valid
  if valid.any():nt+=1
 info={'triangles':len(tri),'nonzero_coverage_triangles':nt,'degenerate':deg,'outside':int(np.any((tri[:,:,:2]<-1e-6)|(tri[:,:,:2]>1+1e-6),axis=(1,2)).sum()),'size':n,'hit':int((hits>0).sum()),'multi':int((hits>1).sum()),'layers':int(hits.max())}
 return hits[::-1],info
info={'coverage':{}}
for k in data.files:
 t=data[k]
 n=4096 if k.startswith('Material')else 512 if k=='Iris'else 1024
 h,r=raster(t,n)
 info['coverage'][k]=r
 print(k,r,flush=True)
 if k in ('FaceNeutral','Iris'):
  if k=='FaceNeutral':
   ear=(t[:,:,0].max(1)<.22)&(t[:,:,1].max(1)<.23)
   eh=t[ear]
   primary,_=raster(t[~ear],n)
  else:eh=t
  left,l=raster(eh[eh[:,:,2].mean(1)>0],n);right,r=raster(eh[eh[:,:,2].mean(1)<0],n)
  valid=(left>0)&(right>0)
  info[k]={'plus':l,'minus':r,'both':int(valid.sum()),'either':int(((left+right)>0).sum()),'overlap_fraction':float(valid.sum()/((left+right)>0).sum())}
  if k=='FaceNeutral':
   validEar=valid.copy()
   info[k]['selected_covered']=int(((primary+right)>0).sum())
   info[k]['selected_overlap']=int(((primary+right)>1).sum())
   info[k]['unpaired_hit']=int(((left>0)&(right==0)).sum())
   info[k]['margin']={}
   try:
    import cv2
    nearby=cv2.dilate((right>0).astype('uint8'),np.ones((25,25),np.uint8))
    info[k]['margin']['uncovered_plus_after_12px']=int(((nearby==0)&(left>0)).sum())
   except ImportError:pass
  print(info[k],flush=True)
def rgb(f):
 z=Image.open(f);assert z.mode=='RGB'and z.size==(1024,1024)
 return np.asarray(z).astype('float32')
def measures(im,mask):
 values=[]
 for ax in [0,1]:
  valid=mask&np.roll(mask,1,axis=ax)
  if ax==0:valid[0,:]=False
  else:valid[:,0]=False
  a,b=im[valid],np.roll(im,1,axis=ax)[valid]
  values.append(abs(a-b).mean(1))
 x=np.concatenate(values)
 return dict(count=int(mask.sum()),median_color=np.round(np.median(im[mask],axis=0),3).tolist(),pairs=len(x),step_mean=round(float(x.mean()),4),p95=round(float(np.percentile(x,95)),4),p99=round(float(np.percentile(x,99)),4),large=int((x>20).sum()),pinholes=int((im[mask].max(1)<20).sum()))
Y,X=np.mgrid[0:1024,0:1024]
zones={'ear':validEar,'face':primary>0,'smooth_cheek':(primary>0)&(Y>505)&(Y<653)&(np.abs(X-512)>95)&(np.abs(X-512)<260),'nose':(primary>0)&(Y>492)&(Y<604)&(abs(X-512)<38),'lip':(primary>0)&(Y>625)&(Y<674)&(abs(X-512)<62),'chin':(primary>0)&(Y>691)&(Y<806)&(abs(X-512)<116)}
images=['FaceOriginal.png','FaceTemp.png','FaceNeutral.png']
info['maps']={}
for n in images:
 f=d/n;im=rgb(f)
 info['maps'][n]=dict(sha=sha(f),size=f.stat().st_size,regions={key:measures(im,v)for key,v in zones.items()})
 print(n,info['maps'][n]['regions']['ear'],flush=True)
info['signed_mean_difference']={k:(rgb(d/'FaceNeutral.png')[mask]-rgb(d/'FaceTemp.png')[mask]).mean(0).tolist()for k,mask in zones.items()}
if opt.check_sources:
 import base64
 app=next((root/'3D角色网页').glob('*V41-互动测试.html'))
 info['old_web']=dict(app=app.name,sha=sha(app),contains=base64.b64encode((d/'FaceTemp.png').read_bytes())in app.read_bytes())
 info['sources']={}
 for f in opt.textures.glob('*.png'):
  im=Image.open(f)
  item=dict(sha=sha(f),mode=im.mode,w=im.width,h=im.height)
  if f.name.startswith('Material'):
   orig=next((root/'References/Keystone_MMD_Original').rglob(f.name))
   item.update(source=orig.name,same=sha(orig)==sha(f))
   assert item['same']
  if f.name=='FaceNeutral.png':assert item['sha']==sha(d/'FaceOriginal.png')
  info['sources'][f.name]=item
 # Re-read V41 isolation tests for actual RGB differences. Never package control textures as replacements.
 p0=root/'3D角色网页/_work/stone41/diagnosis'
 results={}
 for a,b,desc in [('orig','nojaw','jaw_effect'),('nojaw','no_both','duplicate_effect'),('no_both','one_warm','double_ear'),('one_warm','one_cool','ear_sides')]:
  x=rgb(p0/(a+'.png'));y=rgb(p0/(b+'.png'))
  q=abs(x-y).mean(2)
  results[desc]={k:dict(mae=float(q[t].mean()),over2=int((q[t]>2).sum()),over8=int((q[t]>8).sum()),over20=int((q[t]>20).sum())) for k,t in zones.items()}
 info['v41_controls']=results
 assert sha(p0/'one_warm.png')==sha(d/'FaceTemp.png')
 assert sha(p0/'orig.png')==sha(d/'FaceOriginal.png')
else:
 prev=p/'audit.json'
 if prev.is_file():
  x=json.loads(prev.read_text('utf8'))
  for k in ('old_web','sources','v41_controls'):info[k]=x.get(k)
(p/'audit.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf8')

