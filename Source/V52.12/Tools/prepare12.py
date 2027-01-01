from pathlib import Path
import shutil,hashlib,json
r=Path(__file__).resolve().parents[1];p=r.parent/'V52.11'
proof={}
def transfer(f):
 d=r/f.relative_to(p)
 d.parent.mkdir(parents=True,exist_ok=True)
 if not d.exists():shutil.copyfile(f,d)
 assert d.stat().st_size==f.stat().st_size
 proof[str(d.relative_to(r))]=hashlib.sha256(d.read_bytes()).hexdigest()
for k in ('D','X'):
 for s in ['refs'+k+'.npz','film'+k+'.source.json','film'+k+'.json','film'+k+'.npy']:transfer(p/'Temp'/s)
 for folder in ['Study','Film']:
  for f in (p/'Review'/folder).glob(k+'-*.webp'):transfer(f)
 transfer(p/'Audit'/('strain'+k+'.json'))
for f in (p/'Review/Studio').glob('B3-*.webp'):
 if not f.name.startswith('B3-pin'):transfer(f)
for s in ['seams11.json','refs10.json','refsVerify10.json']:transfer(p/'Audit'/s)
(r/'Audit/reused.json').write_text(json.dumps(proof,indent=1),'utf8')
