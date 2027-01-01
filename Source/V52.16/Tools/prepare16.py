from pathlib import Path
import shutil,json,hashlib
r=Path(__file__).resolve().parents[1];q=r.parent/'V52.15';cache={}
def copy(p,t):
 if not t.exists():shutil.copyfile(p,t)
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 assert h==hashlib.sha256(t.read_bytes()).hexdigest()
 cache[str(t.relative_to(r))]=h
for k in ['D','X']:
 n=k
 for p in (q/'Review').glob('*/'+k+'-*.webp'):
  copy(p,r/'Review'/p.parent.name/(n+p.name[len(k):]))
 if k in ("D","X"):
  for s in ['refs'+k+'.npz','film'+k+'.json']:copy(q/'Temp'/s,r/'Temp'/s)
  copy(q/'Audit'/f'strain{k}.json',r/'Audit'/f'strain{k}.json')
for f in ('refs10','refsVerify10'):copy(q/f'Audit/{f}.json',r/f'Audit/{f}.json')
(r/'Audit/reuse.json').write_text(json.dumps(cache),'utf8')
