"""Verify decoded frame count, dimensions, frame rate and JPEG vs MP4 mean luma."""
import cv2
import numpy as np
from pathlib import Path
import json
p=Path(__file__).resolve().parent
result={}
for job,keyword in [('plus','七段动作八向检查'),('wave','挥手接缝对照')]:
    path=p/('基石少女-V50-'+keyword+'.mp4')
    meta=json.loads((p/(job+'.json')).read_bytes())
    cap=cv2.VideoCapture(str(path))
    assert cap.isOpened(),path
    fps=cap.get(cv2.CAP_PROP_FPS)
    assert fps==meta['fps']
    count=0
    errors=[]
    while True:
      ok,frame=cap.read()
      if not ok: break
      assert frame.shape[:2]==(meta['height'],meta['width'])
      assert frame.std()>10
      src=p/'Frames'/('movie-%s-%04d.jpg'%(job,count))
      if src.is_file() and count%16==0:
        ref=cv2.imread(str(src))
        errors.append(float(cv2.absdiff(frame,ref).mean()))
      count+=1
    cap.release()
    assert count==meta['count']
    result[job]=dict(file=path.name,bytes=path.stat().st_size,frames=count,fps=fps,width=meta['width'],height=meta['height'],seconds=count/fps,reference_samples=len(errors),max_mean_absdiff=max(errors) if errors else None)
    print(result[job])
(p/'videos.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),'utf-8')

