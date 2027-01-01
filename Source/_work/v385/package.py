from pathlib import Path
import shutil,os,sys,hashlib,zipfile
p=Path(__file__).resolve().parent;b=p.parent/'v39';root=p.parents[1];d=p/'delivery'
def copy(n,z=None):
 path=Path(n);a=p/path if not path.is_absolute() else path;t=d/(z or n)
 t.parent.mkdir(parents=True,exist_ok=True)
 if t.exists() and t.stat().st_size==a.stat().st_size and t.stat().st_mtime_ns==a.stat().st_mtime_ns:return
 shutil.copy2(a,t)
def check(path):
 s=hashlib.sha256()
 with path.open('rb')as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):s.update(chunk)
 return s.hexdigest()
copy(b/'base.blend','source.blend')
copy(next((root/'References/Keystone_MMD_Original').rglob('README_使用说明.txt')),'credits/README_使用说明.txt')
for sub in ('data','clips','cards'):
 for a in (p/sub).rglob('*'):
  if a.is_file()and a.suffix.lower()in ('.json','.txt','.npz','.bvh','.md','.py','.png'):copy(a.relative_to(p))
for n in 'bvh385 library385 retarget compose sample solver wind clearance build bake sole heel verify rebuild finalcam styles edit gpu shoecheck contact/garments contact/actual trim/sim wing/sim sk/sim'.split():copy(n+'.py')
for n in 'actions anchorB anchorC v38accept clearance hair hairTrace live_build retarget_rebuild shoe_B shoe_base shoe_studio shoe_studio2 spans spansA sk/cache wing/wing_diagnostics trim/dynamics cuff'.split():copy(n+'.json')
for n in 'rig.json shoe.npz guide.npz haircache.npz plant.npy heel.npy cards.ps1 intro.txt ACTIONS.md'.split():copy(n)
if (p/'styles.json').exists():
 src=(p/'index.html').read_text('utf8').replace('STYLE_ROWS',(p/'styles.json').read_text('utf8'))
 (p/'index.html').write_text(src,encoding='utf8')
if 'stage'in sys.argv:print('Staged',d,flush=True);sys.exit()
copy('studio2.blend','studio.blend');copy('motion5.blend','motion.blend')
for n in 'ABC.mp4 qaFinal.json cut.json revised.json styles.json validation.json framecheck.json index.html README.txt recheck.log foot3.log cuff5.log review.py framecheck.py timed.py timed.json parity.py parity.json recalc.log'.split():copy(n)
for a in (p/'views/Styles').glob('*.png'):copy(a.relative_to(p))
files=sorted(a for a in d.rglob('*')if a.is_file()and a.name!='SHA256SUMS.txt')
sums={str(a.relative_to(d).as_posix()):check(a)for a in files}
f=d/'SHA256SUMS.txt';f.write_text(''.join(val+'  '+key+'\n'for key,val in sums.items()),'utf8');files.append(f)
target=root/'基石少女-v38.5至v39-真人动捕复测.zip'
with zipfile.ZipFile(target,'x',compresslevel=4)as z:
 for a in files:z.write(a,a.relative_to(d),compress_type=zipfile.ZIP_STORED if a.suffix in ('.blend','.png','.mp4','.npz')else zipfile.ZIP_DEFLATED)
print('stored',target.stat().st_size,len(files),flush=True)
with zipfile.ZipFile(target)as z:
 assert len(z.namelist())==len(files) and z.testzip()is None
 for n,h in sums.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
print('HASH CRC OK',check(target),flush=True)