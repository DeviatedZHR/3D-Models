from pathlib import Path
import shutil,json,hashlib
r=Path(__file__).resolve().parents[1];q=r.parent/'V52.13';cache={}
def copy(p,t):
 if not t.exists():shutil.copyfile(p,t)
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 assert h==hashlib.sha256(t.read_bytes()).hexdigest()
 cache[str(t.relative_to(r))]=h
for k in ['D','X','U1']:
 n='A0'if k=='U1' else k
 for p in (q/'Review').glob('*/'+k+'-*.webp'):
  if k=='U1' and p.parent.name=='Film':continue
  copy(p,r/'Review'/p.parent.name/(n+p.name[len(k):]))
 if k=='U1':
  for z in ['film','tris']:copy(q/'Temp'/f'{z}U1.npy',r/'Temp'/f'{z}A0.npy')
  copy(q/'Temp/U1.npz',r/'Temp/A0.npz')
 else:
  for s in ['refs'+k+'.npz','film'+k+'.json']:copy(q/'Temp'/s,r/'Temp'/s)
  copy(q/'Audit'/f'strain{k}.json',r/'Audit'/f'strain{k}.json')
for f in ('refs10','refsVerify10'):copy(q/f'Audit/{f}.json',r/f'Audit/{f}.json')
(r/'Audit/reuse.json').write_text(json.dumps(cache),'utf8')

