from pathlib import Path
import cv2,numpy as np,hashlib,json
p=Path(__file__).resolve().parent;r=p
info={}
for k,label in dict(Guide48='侧移跨身引导-合成',Seat48='坐起同帧',Raw48='基础蒙皮与自动',Low48='前后低机位',Wrist48='腕部试验与主线',Proof48='新录制独立验证',Extra48='袖身与肩部复查',Audit48='全部验证轨道四向',Legacy48='历史673帧四向').items():
 if k=='Proof48'and not (p/(k+'.json')).exists():continue
 src=p/('基石少女-V48-'+label+'.mp4')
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
 assert doc['frames'] and all(q['id']!=r['id'] or r['frame']==q['frame']+1 for q,r in zip(doc['frames'],doc['frames'][1:]))
 assert fps==24 and n==doc['count'] and min(dev)>8
 v.release()
 info[k]=dict(file=src.name,n=n,fps=fps,seconds=n/24,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),minSpatialDeviation=min(dev),meanTemporalDifference=np.mean(diff),maxTemporalDifference=max(diff))
 print(k,n,min(dev),max(diff),flush=True)
(r/'films48.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
