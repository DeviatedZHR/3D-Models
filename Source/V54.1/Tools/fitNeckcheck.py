from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R/'Audit'
h=hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
assert h.startswith('970a598f')
for k in ['collarAnim','collarWidths','collarGuard','hood','collarSealing','cuffFormal','fitNeck']:
 d=json.loads((A/(k+'.json')).read_text('utf8'));b=json.loads((T/f'fitNeck_{k}_3c665ed7.json').read_text('utf8'))
 assert (d.get('sha') or d.get('hash') or d.get('guard',{}).get('hash') or d.get('B1',{}).get('sha') or d['project_hash'][-1])==h,k
 if k in ('collarAnim','cuffFormal','hood'):assert d['frames']==b['frames'],k
 if k=='fitNeck':
  for m in ['current','previous','A1']:
   for t in ['F037','F130','F171','shape']:assert d['data'][m][t]==b['data'][m][t],(m,t)
 if k=='collarSealing':
  for m in ('A1','B1'):assert d[m]['views']==b[m]['views']
 if k=='collarGuard':assert d['guard']['controls']==b['guard']['controls']
 print(h[:8],k,'ok')

