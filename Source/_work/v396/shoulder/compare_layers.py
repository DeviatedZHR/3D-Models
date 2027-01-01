"""Compare an actual reopened integrated project with D and the isolated shoulder response."""
from pathlib import Path
import numpy as np, json, sys
p=Path(__file__).resolve().parent
k=sys.argv[1] if len(sys.argv)>1 else 'integrated'
s=json.loads((p/'more.json').read_text())['E']
h=json.loads((p/(k+'.json')).read_text())
u=h['E']
fields=('sleeve','seam','seamGap','collar','badgeDelta','bridge','bones')
out={}
for kind,source in [('D',h['D']),('shoulder_only',s)]:
 m={}
 for q in fields:
  a=np.array([d[q] for d in source.values()]);b=np.array([d[q] for d in u.values()])
  if q=='bones':
   delta=np.linalg.norm(b-a,axis=2)
   m[q]=dict(peak=delta.max(0).round(6).tolist(),peak_frame=[int(list(s)[i])for i in delta.argmax(0)],maxSecondDifference=np.linalg.norm(np.diff(b,2,axis=0),axis=2).max(0).round(6).tolist(),armOrder=['UpperArm.L','Forearm.L','Wrist.L'])
  else:m[q]=dict(maxSource=np.max(a,axis=0).round(5).tolist(),maxIntegrated=np.max(b,axis=0).round(5).tolist(),maximumAbsoluteChange=np.abs(a-b).max(0).round(5).tolist())
 out[kind]=m
out['sha256']=h['sha256']
(p/(k+'_layers.json')).write_text(json.dumps(out,indent=1,ensure_ascii=False),'utf8')
print('joint offsets',out['shoulder_only']['bones'])
