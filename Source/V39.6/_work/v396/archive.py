from pathlib import Path
import json,hashlib,sys,zipfile,importlib.metadata as meta
p=Path(__file__).resolve().parent;d=p.parent/'v395';r=p.parents[1]
N=json.loads((p/'names.json').read_text('utf8'))
(p/'requirements.txt').write_text(''.join(z+'=='+meta.version(z)+'\n'for z in ('numpy','scipy','numba','opencv-python')if z.lower()in {i.name.lower()for i in meta.distributions()}),'utf8')
fs={}
def add(f,n=''):
 assert f.is_file(),f
 fs[n or f.relative_to(r).as_posix()]=f
for f in p.iterdir():
 if f.suffix in ['.py','.ps1','.md','.csv','.js','.txt','.json']and f.name not in ('reserved.json','checkE.json','fit.json','minifit.json','inspect0.py'):add(f)
for n in ('supp.html','layers.mp4','refine.npz','safe.npz','relief.npy','cloth.npz'):add(p/n)
for n in ('approved.blend','auditB.json','README.md','spans.json'):add(d/n)
for f in (p/'boards').glob('*.jpg'):add(f)
for folder in ('held','palm','shoulder'):
 for f in (p/folder).rglob('*'):
  if not f.is_file()or '__pycache__'in f.parts:continue
  if folder=='held':
   if f.suffix in ('.py','.ps1','.md','.svg','.png','.json','.npy') or f.name=='speed396.npz':add(f)
  elif folder=='shoulder':
   if f.name in ('final.py','integrated.py','method.md','summarise.py','verify.py','compare_layers.py')or f.suffix=='.json'and f.stem.startswith(('endcheck','more','holdtest','integrated')):add(f)
  elif f.name in ('sample.py','final.py','solve.py','seat.py','seat_soft.py','softcheck.py','soft_report.py','witness.py','report.py','zones.py','blind_follow.py','regression.py','rescue.py','seat32.py','seat32_report.py','zone_ref.npy','soft.npz','controls.npz','settle.npz','sit32_lap_only.npz','summary.json','trace.csv')or f.suffix=='.md'or f.suffix=='.json'and f.stem.startswith(('zones_','after_blind','seat32','witness_','follow')):add(f)
for f in (p.parent/'v385/data').rglob('*'):
 if f.suffix in ('.md','.txt'):add(f)
for f in (r/'References/Keystone_MMD_Original').rglob('README_使用说明.txt'):add(f)
add(p/'README.md','README.md')
if 'preview'in sys.argv:print(len(fs),sum(f.stat().st_size for f in fs.values())/1e6);sys.exit()
for n in N[:4]:add(r/n)
assert len(list((p/'boards').glob('*.jpg')))==48
target=r/N[4]
def h(f):
 with f.open('rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
manifest={k:h(f)for k,f in fs.items()}
with zipfile.ZipFile(target,'x',compression=8,compresslevel=4)as a:
 for n,f in fs.items():a.write(f,n,compress_type=0 if f.suffix in ('.blend','.jpg','.png','.mp4')else 8)
 a.writestr('SHA256.json',json.dumps(manifest,ensure_ascii=False,indent=1))
print(len(fs),target.stat().st_size,flush=True)
with zipfile.ZipFile(target)as a:
 assert len(a.namelist())==len(fs)+1
 for k,z in json.loads(a.read('SHA256.json')).items():
  with a.open(k)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==z,k
print('VERIFIED',h(target))
