"""Re-score Blender's mesh-space triangle-pair tables without filtering away single-frame contacts."""
from pathlib import Path
import csv, json, numpy as np
root=Path(__file__).resolve().parent
F=np.r_[701:1277,1301:1398]
M={"v43":"ref_hits.csv","v44":"final_hits.csv"}
def columns(*names):return list(names)
def cross(a,b):return [f'{i}_{j}' for i in a for j in b]
SK=[940,944,946];P=[848,844];METS=[951,952,953]
Q={
 "handL":cross([848],SK),"handR":cross([844],SK),
 "handBoth":cross(P,SK),"handLeg":cross(P,[849]),"handPants":cross(P,[850]),
 "handMetal":cross(P,METS),"handTie":cross(P,[948]),"fingersCuff":columns('941_848','942_844'),
 "legSkirt":cross([849],SK),"pantsSkirt":cross([850],SK),"lowerSkirt":cross([849,850],SK),
 "sleeveSkirt":cross([938,939],SK),"cuffSkirt":cross([941,942],SK),"sleeveMetal":cross([938,939,941,942],METS),
 "attachedTrim":columns('951_940','951_944','951_946','952_940','953_940'),
 "skirtLayers":columns("940_944","940_946","944_946"),
 "cuffMount":columns("941_955","942_956")
}
windows={'all':(701,1397),'main':(701,1276),'turn':(1301,1397),'greet':(790,796),'lapel':(892,896),'rise':(1057,1065),'walk':(1182,1192)}
keys=[719,736,750,790,793,796,844,893,894,1057,1058,1062,1065,1192,1344]
out={'groups':Q,'ranges':windows,'markers':{}}
for v,name in M.items():
 with open(root/name,newline='') as f:rows=list(csv.DictReader(f))
 assert np.array_equal(np.array([int(t['frame']) for t in rows]),F)
 series={k:np.array([sum(int(t[i]) for i in names) for t in rows])for k,names in Q.items()}
 out[v]={}
 for w,(s,e) in windows.items():
  m=(F>=s)&(F<=e)
  out[v][w]={}
  for k,x in series.items():
   y=x[m]
   out[v][w][k]={'n':len(y),'hitFrames':int(sum(y>0)),'pairs':int(y.sum()),'max':int(y.max()),'peak':int(F[m][y.argmax()])if y.sum()else None}
 out['markers'][v]={int(f):{key:int(series[key][F==f][0])for key in Q}for f in keys}
(root/'contacts.json').write_text(json.dumps(out,indent=1))
for k in Q:
 print(k,*(list(out[v]['all'][k].values())[1:3]for v in M))
