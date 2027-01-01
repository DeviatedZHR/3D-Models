from pathlib import Path
import zipfile,hashlib,sys,json,os
d=Path(__file__).resolve().parents[1]
os.chdir(d)
l='基石少女-V42-'
def group(*patterns):
 return {p for pat in patterns for p in d.glob(pat) if p.is_file() and p.name!='check.html' and '__pycache__' not in str(p)}
web=group('Site/**/*','Work/bundle.py','Work/play.py','Work/release.py','*API.md')
def pack(files,name):
 rows={}
 path=Path(l+name+'.zip')
 assert len(files)>12
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True)as z:
  for f in sorted(files):
   k=f.relative_to(d).as_posix()
   with f.open('rb')as h:rows[k]=hashlib.file_digest(h,'sha256').hexdigest()
   z.write(f,'V42/'+k,compress_type=zipfile.ZIP_STORED if f.suffix.lower()in ['.png','.gz','.jpg','.blend','.webp','.npz','.mp4']else zipfile.ZIP_DEFLATED)
  z.writestr('V42/SHA256SUMS.txt',''.join(f'{v}  {k}\n'for k,v in rows.items()))
 with zipfile.ZipFile(path)as z:
  assert not z.testzip()
  for k in rows:
   assert hashlib.sha256(z.read('V42/'+k)).hexdigest()==rows[k]
 print(path.name,len(rows),path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
if 'web' in sys.argv:pack(web,'ThreeJS工程')
if 'full' in sys.argv:
 files=web|group('*.blend','*.mp4','*.md','Source/**/*','*.html','Export/*.py','Export/*.csv','Export/*.json','Export/*.mjs','Export/*.md','Export/baseline/*','Export/*.glb','Eyes/*.py','Eyes/*_samples.npz','Eyes/*_check.json','Eyes/measurement.json','Eyes/lock.npz','Eyes/mapping.npz','Eyes/source42.npz','Eyes/Frames/*.png','Eyes/native/*.py','Eyes/native/*.js','Eyes/native/*.json','Bake/*','Work/summary.in','Bake/*.py','Bake/*.json','Bake/charts.npz','Bake/bakeproof.png','Review/*.html','Review/*.json','Review/A/*.png','Review/B/*.png','Review/C/*.png','Review/C/shots2.json','Review/Extra/*.png','Review/Extra/ext2.json','Review/Final.png','Review/Journal2.png','Review/Mobile.png','Review/Report2.png','Review/NoAA.png','Review/Compare.png','Review/Take/take1.json','Work/*.py','Work/views.json','Work/textures.json','Work/hook.js','Work/gate.js','Work/ui-check.js','Work/movie.js','Work/mobile.html','Work/measure.log','Work/finaleye.log','Work/inspect.txt')
 files={f for f in files if f.name not in ['port.py','server.py']}
 assert len(list(Path('Review/A').glob('*.png')))==16
 pack(files,'独立归档')
