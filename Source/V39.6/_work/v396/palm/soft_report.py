"""Merge identical unaffected geometry with the independent settle-layer retest.
Requires zones.py on D and on the un-settled candidate, seatcheck.py for all changed poses."""
from pathlib import Path
import json,numpy as np,runpy,sys
p=Path(__file__).parent
D=json.loads((p/'zones_D.json').read_text('utf-8'));E=json.loads((p/'zones_E.json').read_text('utf-8'));Y=json.loads((p/'zones_soft.json').read_text('utf-8'))
H=Y['frames']
for h in 'LR':
 print('Body',h,sum(sum(v[h]['cut_pairs'][:2])for v in H.values()))
 print('Cloth',h,[(t,v[h]['cut_pairs'][2:])for t,v in H.items()if sum(v[h]['cut_pairs'][2:])])
for n in ('mutual','internal'):
 print(n,[(t,v[n])for t,v in H.items()if np.sum(v[n])])
q=np.load(p/'soft.npz')['q']
assert all(str(t+701) in H for t in np.where(np.linalg.norm(q,axis=(1,2))>0.)[0])
assert Y['vertices']==E['vertices']
E['frames'].update(H)
(p/'zones_post.json').write_text(json.dumps(E,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
(p/'witness_post.json').write_bytes((p/'witness_E.json').read_bytes())
sys.argv=['report.py','post'];runpy.run_path(str(p/'report.py'))

