from pathlib import Path
import re
r=Path('../V53.2')
for p in (r/'Tools').glob('*.*'):
 if p.stem in ['ease532','skin532','skirt532','sleeve532','polish532']:continue
 out=Path('Tools')/p.name.replace('532','533')
 if out.exists():continue
 s=p.read_text(encoding='utf8').replace('V53.2','V53.3').replace('V53.1','V53.2').replace('R0','S0').replace('R1','S1').replace('Q1','R1')
 s=re.sub(r'(?<=[a-zA-Z])532','533',s)
 s=s.replace("startswith('R')","startswith('S')").replace("startsWith('R')","startsWith('S')").replace('3943c56dbc51b267497df680078a44595e3a921945146e88c53760f2310e2541','0d6e9386fb74101aa89b1c5431240b2b3e970f88546328c108ec441d54917df7')
 if p.name=='build532.py':
  s=s.replace("['ease533','skirt533','sleeve533','polish533','skin533']","['legs533','arms533','torso533','shoulder533']").replace("裙摆、袖线和肩部形变","肩线与全身灰模精修")
 s=s.replace("袖线与裙摆","肩线与全身精修")
 if p.name=='prepare532.py':s+="""
for n in ['sewn','mcp']:copy(q/'Temp'/(n+'R1.npz'),r/'Temp'/(n+'S0.npz'))
copy(q/'Audit'/'hitsR1.json',r/'Audit'/'hitsS0.json')
(r/'Audit/reuse.json').write_text(json.dumps(cache),'utf8')
"""
 out.write_text(s,encoding='utf8')
for p in r.glob('*.cmd'):
 Path(p.name.replace('53.2','53.3')).write_bytes(p.read_bytes().replace(b'53.2',b'53.3').replace(b'532',b'533'))
