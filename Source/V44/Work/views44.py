from pathlib import Path
import json,math
p=Path(__file__).resolve().parent
base=json.loads((p/'views43.json').read_text('utf-8-sig'))
roots={i:(x,y)for i,x,y,z in json.loads((p.parent/'Review/trajectories.json').read_bytes())['root']}
frames=[*range(790,797),893,894,*range(1057,1066),*range(1182,1193),1344]
focus=[793,796,893,894,1057,1062,1065,1182,1192,1344]
for f in frames:
 x,y=roots[f]
 for typ in ['face','side','zoom']:
  detail=typ=='zoom'
  z=(.80 if f<1000 else .65 if f<1100 else .78)
  yaw=0 if typ=='face' else math.pi*.5 if typ=='side' else (-.65 if f>1100 else .5)
  a=f in focus
  base.append(dict(id=typ+str(f),frame=f,yaw=yaw,pitch=.16 if detail else .025,span=(.67 if detail else 1.74),cx=x,cy=y,z=z if detail else .87,w=(820 if a else 448) if detail else (480 if a else 306),h=(600 if a else 332) if detail else (710 if a else 454),light=-.5585053606381855))
(p/'views44.json').write_text(json.dumps(base),'utf8')