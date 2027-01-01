"""Two independent ZIPs with complementary trees. The second can also run alone as the viewer."""
import zipfile,sys,hashlib
from pathlib import Path
r=Path(__file__).resolve().parents[1]
out=r/'Delivery';out.mkdir(exist_ok=True)
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def package(k):
 if k=='Blender':
  files=[p for d in ('Model/Blender','Motion/Blender')for p in (r/d).iterdir() if p.is_file() and p.suffix in ['.blend','.json']]
  assert len(files)==6
  label='基石少女-V50-Blender双版与动作库.zip'
 else:
  label='基石少女-V50-网页与重算工程.zip'
  files=[r/name.split('  ',1)[1]for name in (r/'Baseline.sha256').read_text('utf8').splitlines() if not name.split('  ',1)[1].startswith(('Model/Blender/','Motion/Blender/'))]
  files.append(r/'Baseline.sha256')
  files+=list(r.glob('*.md'))
 with zipfile.ZipFile(out/label,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for f in sorted(set(files)):
   z.write(f,'V50/'+f.relative_to(r).as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix in ['.blend','.gz','.webp','.jpg','.png','.npz','.mp4'] else zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(out/label) as z:
  assert not z.testzip()
  print(k,len(z.namelist()),(out/label).stat().st_size,sha(out/label))
if __name__=='__main__':package(sys.argv[1])

