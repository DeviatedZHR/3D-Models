from pathlib import Path
import hashlib,zipfile,os,shutil
p=Path(__file__).resolve().parent
root=p.parent.parent
out=root/'基石少女-v39-独立归档.zip'
master=p/'master.blend'
if not (p/'assembly39.blend').exists():
 master.rename(p/'assembly39.blend')
if not master.exists():
 shutil.copyfile(p/'release.blend',master)
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as s:
  for block in iter(lambda:s.read(1024**2),b''):h.update(block)
 return h.hexdigest()
assert digest(master)==digest(p/'release.blend')
paths={}
def add(f,n):
 assert f.is_file(),str(f)
 assert n not in paths
 paths[n]=f
for n in 'index.html README.txt motion.mp4 master.blend plates/hair.jpg plates/wind.jpg plates/garment.jpg'.split():add(p/n,n)
for n in ('sample.py wind.py solver.py hair.json clearance.py bake.py build.py intro.txt stress.py sk/sim.py trim/sim.py wing/sim.py base.blend rebuild.py sk/cache.json trim/dynamics.json wing/wing_diagnostics.json haircache.npz clearance.json guide.npz hairTrace.json gravity_check.json sk/README.txt trim/README.txt wing/README.txt').split():add(p/n,'recalc/'+n)
for n in 'qaFull.json videoqa.json sk/verify_final.json wing/wing_bvh.json wing/stress.json wing/contact_unit.json trim/master_contact.json trim/release_contact.json trim/v38_pair.json audit.json alltest.py vcheck.py'.split():add(p/n,'qa/'+n)
add(root/'References/Keystone_MMD_Original/白毛少女/README_使用说明.txt','credits/README_使用说明.txt')
for d in ['final','fixed']:
 for f in sorted((p/'views'/d).glob('*.png')):add(f,f.relative_to(p).as_posix())
for i in [959,960,961]:
 n=f'{i}_21_coat.png'
 add(p.parent/'v38/views/inspect'/n,'views/old/'+n)
print('files',len(paths),'bytes',sum(f.stat().st_size for f in paths.values()),flush=True)
with zipfile.ZipFile(out,'x') as z:
 lines=[]
 for n,f in sorted(paths.items()):
  z.write(f,n,zipfile.ZIP_DEFLATED if f.suffix in ['.txt','.html','.py','.json'] else zipfile.ZIP_STORED)
  lines.append(digest(f)+'  '+n)
 z.writestr('SHA256SUMS.txt','\n'.join(lines)+'\n')
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for n in ['master.blend','recalc/base.blend','motion.mp4']:
  assert hashlib.sha256(z.read(n)).hexdigest()==digest(paths[n])
print('CRC OK',out,out.stat().st_size,digest(out))
