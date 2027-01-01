from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,os
R=Path(__file__).resolve().parents[1];S=R/'Delivery'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[R/'README.md']+sorted([p for f in ['Tools','Mapping','Audit']for p in (R/f).glob('*')if p.is_file() and p.suffix in ['.py','.js','.html','.ps1','.json','.csv']])
manifest={}
for p in files:
 if p.suffix=='.py':compile(p.read_bytes(),p.name,'exec')
 if p.suffix=='.json':json.loads(p.read_bytes())
 manifest[p.relative_to(R).as_posix()]=sha(p)
for p in [*S.glob('*.html'),*S.glob('*.mp4'),*S.glob('*.png'),*R.glob('Blender/*.blend')]:manifest[p.relative_to(R).as_posix()]=sha(p)
dest=S/'基石少女-V52.13-检测与复建.zip'
assert not dest.exists()
with ZipFile(dest,'x',compression=ZIP_DEFLATED,compresslevel=7)as z:
 for p in files:z.write(p,p.relative_to(R).as_posix())
 z.writestr('SHA256.json',json.dumps(manifest,ensure_ascii=False,indent=1))
with ZipFile(dest)as z:
 assert z.testzip()is None
 for f in z.namelist():
  if f!='SHA256.json':assert hashlib.sha256(z.read(f)).hexdigest()==manifest[f]
print(len(files),dest.name,dest.stat().st_size,sha(dest))
