from pathlib import Path
import cv2,numpy as np,hashlib,json
p=Path(__file__).resolve().parent;r=p
info={}
for k,label in dict(Seat='坐起前后视角',Layers='坐起分层环绕',Joints='关节与权重',Proof='独立动作与代理',Raw='坐起原始与自动').items():
 src=next(p.glob('*'+label+'.mp4'))
 v=cv2.VideoCapture(str(src));n=0;fps=v.get(cv2.CAP_PROP_FPS)
 mean=[];dev=[];diff=[];last=None
 while True:
  ok,img=v.read()
  if not ok:break
  assert img.shape[:2]==(1050,1600)
  x=cv2.cvtColor(img[90:898:4,90:1350:4],cv2.COLOR_BGR2GRAY)
  mean.append(x.mean());dev.append(x.std())
  if last is not None:diff.append(cv2.absdiff(last,x).mean())
  last=x;n+=1
 doc=json.loads((r/(k+'.json')).read_bytes())
 assert fps==24 and n==doc['count'] and min(dev)>8
 v.release()
 info[k]=dict(file=src.name,n=n,fps=fps,seconds=n/24,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),minSpatialDeviation=min(dev),meanTemporalDifference=np.mean(diff),maxTemporalDifference=max(diff))
 print(k,n,min(dev),max(diff),flush=True)
(r/'films.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
