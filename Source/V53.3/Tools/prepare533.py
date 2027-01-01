from pathlib import Path
import shutil,json,hashlib
r=Path(__file__).resolve().parents[1];q=r.parent/'V53.2';cache={}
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

for p in (q/'Review').glob('*/R1*.webp'):
 copy(p,r/'Review'/p.parent.name/('S0'+p.name[2:]))
for label in ('D','X'):
 for p in (q/'Review/Film').glob(label+'G-*.webp'):copy(p,r/'Review/Film'/p.name)
for s in ['R1.npz','filmR1.npy','trisR1.npy','naturalR1.npz','filmR1.source.json','filmR1.json','filmSeq.npz']:copy(q/'Temp'/s,r/'Temp'/s.replace('R1','S0'))
copy(q/'Audit'/'strainR1.json',r/'Audit'/'strainS0.json')
(r/'Audit/reuse.json').write_text(json.dumps(cache),'utf8')

for p in (q/"Review/Studio").glob("video6-*.webp"):copy(p,r/"Review/Studio"/p.name)
copy(q/"Audit/video6.json",r/"Audit/video6.json")

for n in ['sewn','mcp']:copy(q/'Temp'/(n+'R1.npz'),r/'Temp'/(n+'S0.npz'))
copy(q/'Audit'/'hitsR1.json',r/'Audit'/'hitsS0.json')
(r/'Audit/reuse.json').write_text(json.dumps(cache),'utf8')
