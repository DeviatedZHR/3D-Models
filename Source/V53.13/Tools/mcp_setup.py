from pathlib import Path
import re
A=Path(__file__).resolve().parent
for f in ['live13.py','gl13.py']:
 p=A/f;s=p.read_text('utf8')
 s=re.sub(r'(stand|squat|rise|contact|sitting|back|gray|front)12',r'\g<1>13',s)
 if f=='live13.py':
  s=s.replace("('sitting13','坐稳侧面')","('inner13','内搭侧面'),('upper13','举臂侧面'),('rear13','坐稳后幅'),('leaving13','起身后幅'),('sitting13','坐稳侧面')")
  s=s.replace("(0,0,.76)","(0,0,.73)").replace("max(1.4,1.12*","max(1.54,1.21*")
 else:
  s=s.replace("Eight static","Twelve static").replace("('front13',171,0)","('front13',171,0),('inner13',171,83),('upper13',37,96),('rear13',160,138),('leaving13',163,151)")
  s=s.replace("gray=focus=='gray13'","gray=focus=='gray13';inneronly=focus in ('inner13','upper13')").replace("focus=='inner5311'","inneronly").replace("and focus!='inner5311':",":").replace("and focus!='inner5311')","and not inneronly)")
  s=s.replace("groups.setdefault(swatch('0943',False),[]).append(ef[~(mask|inner)]+len(v))","if not inneronly:groups.setdefault(swatch('0943',False),[]).append(ef[~(mask|inner)]+len(v))")
 p.write_text(s,'utf8')

