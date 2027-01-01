"""Archive portable files and verify each entry's digest."""
from pathlib import Path
import zipfile,hashlib,json,sys
D=Path(__file__).resolve().parents[1]
dest=D/'Delivery/基石少女-V52.8-胸扣弧度与厚度工程.zip'
source=[D/'README.md']
data=json.loads((D/'Audit/build.json').read_bytes())
assert len(data['scenes'])==31
for n in ['check','sections','sections-metal','yoke','protection','parts']:
 assert json.loads((D/('Audit/'+n+'.json')).read_bytes())['sha256']==data['sha256']
assert len(list((D/'Review').glob('*.webp')))==160
assert len(list((D/'Parts').glob('*.webp')))==81
for folder in ['Parts','Blender','Audit','Web','Tools','References','Mapping','Review','Delivery']:
 for p in sorted((D/folder).iterdir()):
  if p.is_file() and not p.name.endswith(('.blend1','.zip','.sha256','.log','.bak','.tmp')):source.append(p)
assert len(list((D/'Delivery').glob('*.png')))==11
assert len(list((D/'Delivery').glob('*.html')))==1
files={p.relative_to(D).as_posix():p for p in source}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=''.join(digest(p)+'  '+n+'\n' for n,p in files.items())
if '--verify'not in sys.argv:
 (D/'Audit/manifest.sha256').write_bytes(manifest.encode('utf8'))
 with zipfile.ZipFile(dest,'x')as z:
  for n,p in files.items():z.write(p,'V52.8/'+n,compress_type=zipfile.ZIP_STORED if p.suffix in {'.blend','.png','.webp','.npz'} else zipfile.ZIP_DEFLATED)
  z.write(D/'Audit/manifest.sha256','V52.8/Audit/manifest.sha256')
with zipfile.ZipFile(dest)as z:
 assert len(z.namelist())==len(files)+1
 assert z.read('V52.8/Audit/manifest.sha256')==manifest.encode('utf8')
 for n,p in files.items():assert hashlib.sha256(z.read('V52.8/'+n)).hexdigest()==digest(p),n
print(dest.name,len(files)+1,dest.stat().st_size,digest(dest))
