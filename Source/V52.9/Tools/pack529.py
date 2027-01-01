"""Create an allowlisted review archive and verify each archived file."""
import hashlib, json, zipfile
from pathlib import Path
d=Path(__file__).resolve().parents[1]
assert d.name=='V52.9'
target=d/'Delivery/基石少女-V52.9-Blender工程.zip'
blend=d/'Blender/V52.9-基石少女.blend'
files=[d/'README.md',blend]
for sub,extensions in {'Tools':{'.ps1','.py','.npz','.js','.html'},'Review':{'.webp'},'References':{'.b64','.png'},'Mapping':{'.json','.npz'},'Audit':{'.json','.html'},'Delivery':{'.mp4','.html','.png'}}.items():
 files.extend(f for f in (d/sub).rglob('*')if f.is_file()and f.suffix in extensions and '__pycache__'not in f.parts)
refs=list((d/'Temp/ref').glob('*.webp'))
assert len(refs)==94
files.extend(refs)
assert len({f for f in files if f.suffix=='.webp'})==824
assert len(files)==len(set(files))
assert all(f.resolve().is_relative_to(d)and not f.is_symlink()for f in files)
manifest={}
def sha(fd):
 h=hashlib.sha256()
 while (b:=fd.read(2**20)):h.update(b)
 return h.hexdigest()
with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for f in sorted(files):
  path=f.relative_to(d.parent).as_posix()
  with f.open('rb')as inp:checksum=sha(inp)
  if f==blend:assert checksum==json.loads((d/'Mapping/handoff.json').read_bytes())['sha256']
  manifest[path]=[f.stat().st_size,checksum]
  z.write(f,path,compress_type=zipfile.ZIP_STORED if f.suffix in ('.blend','.webp','.png','.mp4','.npz')else zipfile.ZIP_DEFLATED)
 z.writestr('V52.9/manifest.json',json.dumps(manifest,ensure_ascii=False,indent=1).encode('utf8'))
with zipfile.ZipFile(target)as z:
 assert z.testzip()is None and len(z.namelist())==len(manifest)+1
 assert manifest==json.loads(z.read('V52.9/manifest.json'))
 for f,(size,checksum)in manifest.items():
  assert size==z.getinfo(f).file_size
  with z.open(f)as fd:assert sha(fd)==checksum,f
with target.open('rb')as inp:print('verified',target.name,len(manifest),target.stat().st_size,sha(inp),flush=True)
