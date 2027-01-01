from PIL import Image
from pathlib import Path
import numpy as np
import json,sys
p=Path(__file__).resolve().parent
source='v35' if 'final' in sys.argv else 'v34'
def check(key,stem,frames,R=''):
 out=p/(key+'.png')
 ref=p.parents[1]/source/'views'/(source.upper()+R)/(stem+'.png')
 if not ref.exists() or not out.exists():return None
 a=np.asarray(Image.open(ref).convert('RGBA'),dtype=float);b=np.asarray(Image.open(out).convert('RGB'),dtype=float)
 h,w=a.shape[:2]
 assert b.shape[0]==h and b.shape[1]==w+286, (stem,b.shape,w,h)
 mask=a[:,:,3]>245
 mask[:47,:260]=False;mask[h-56:,:300]=False
 b=b[:,:w,:3]; a=a[:,:,:3]
 d=b-a
 def stats(mask):
  return [int(mask.sum()),np.mean(abs(d[mask]),0).round(2).tolist(),float(round(abs(d[mask]).mean(),2)), np.mean(d[mask],0).round(2).tolist()]
 print(stem,R,stats(mask))
 for x,y in frames:
  q=d[y-12:y+12,x-12:x+12,:].mean((0,1)).round().astype(int)
  print(f'{x}/{y} ' + ' '.join(map(str,q)))
 v=stats(mask)
 return {key:{'comparison':ref.name,'width':w,'height':h,'light':'right' if R else 'default','sampled_pixels':v[0],'mean_abs_rgb':v[1],'mean_abs_8bit':v[2],'web_minus_cycles':v[3]}}
f='test'if source=='v34'else ''
P={}
for name,stem,points,R in [('face','face',[(331,588),(388,634),(553,607),(443,709),(449,777),(515,783),(365,766),(184,331),(758,477),(615,262),(433,336),(279,704),(788,153)],''),('34'if f else 'full','front',[(285,659),(328,659),(402,667),(325,690),(421,669),(295,810),(361,322)],''),('wing','wing',[],''),('torso','torso',[],''),('right','face',[(331,588),(388,634),(553,607),(443,709),(449,777),(515,783),(184,331),(758,477),(615,262),(433,336)],'_R')]:
 result=check(f+name,stem,points,R)
 if result:P.update(result)
(p/(f+'comparison.json')).write_text(json.dumps(P,indent=1),'utf8')
