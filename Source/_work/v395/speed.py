"""Playback timing and decoded-frame validation at native and half speed."""
from pathlib import Path
import cv2,numpy as np,time,json
p=Path(__file__).resolve().parent
rec=[]
for speed in [1.,.5]:
 src=cv2.VideoCapture(str(p/'BCD.mp4'))
 assert src.isOpened()
 values=[];start=time.perf_counter();prior=None;clock=[]
 for k in range(576):
  ok,im=src.read();assert ok and im.shape==(860,1500,3)
  g=cv2.resize(im[100:770,1005:1479],(189,268),interpolation=cv2.INTER_AREA)
  values.append(0. if prior is None else round(float(cv2.absdiff(g,prior).mean()),5));prior=g
  target=(k+1)/(24*speed)
  time.sleep(max(0.,target-(time.perf_counter()-start)))
  clock.append(time.perf_counter()-start-target)
 assert not src.read()[0];src.release();rec.append(dict(playback=speed,elapsed=round(time.perf_counter()-start,3),peak_delay_ms=round(max(clock)*1000,3),frames=len(values),deltas=values))
assert rec[0]['deltas']==rec[1]['deltas']
(p/'speed.json').write_text(json.dumps(rec,indent=1),'utf8')
print([a['elapsed']for a in rec])
