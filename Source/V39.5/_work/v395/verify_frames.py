"""Read every original source image and frame in lockstep. Check framing and render continuity."""
import cv2,numpy as np,json,sys,time
from pathlib import Path
p=Path(__file__).resolve().parent;cv2.setNumThreads(1)
cut=json.loads((p/'cut.json').read_text());allrows=[];prev={}
for index,row in enumerate(cut):
 t=index+701;d=[]
 for col,name in enumerate(row):
  img=cv2.imread(str(p/name),-1)
  assert img is not None and img.shape==(670,474,4),(t,col,name)
  a=img[:,:,3].astype('f')/255.;y,x=np.where(a>.7)
  z=cv2.resize((img[:,:,:3]*a[:,:,None]).astype('uint8'),(142,201),interpolation=cv2.INTER_AREA)
  g=cv2.cvtColor(z,cv2.COLOR_BGR2GRAY);mask=(g>30).astype('uint8')
  before=prev.get(col,(g,mask));previous=before[0]
  flow=cv2.calcOpticalFlowFarneback(previous,g,None,.5,3,15,3,5,1.2,0)
  move=np.linalg.norm(flow,axis=2)[before[1]>0]
  prev[col]=(g,mask)
  d.append([int(y.min()),int(669-y.max()),int(x.min()),int(473-x.max()),round(float(a.sum())),round(float(move.mean()),4),round(float(np.percentile(move,95)),4),round(float(np.abs(g.astype('f')-previous).mean()),4)])
 allrows.append(d)
v=np.array(allrows)
summ=dict(count=len(cut),margin=v[:,:,:4].min(0).tolist(),peak_motion=(np.argmax(v[:,:,6],axis=0)+701).tolist(),repeat=[(np.where(v[1:,j,7]==0)[0]+702).tolist() for j in range(3)],cutEdges={key:[v[f-701,j] .tolist() for j in range(3)]for key,f in [('bow',799),('sit',892),('walk',1083)]},fields=['top','bottom','left','right','area','flow_mean','flow_p95','difference'],frame_metrics=allrows)
(p/'renderQA.json').write_text(json.dumps(summ,indent=1),'utf8');print(summ['margin'],summ['peak_motion'],summ['repeat'])
