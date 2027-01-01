"""Collect final outputs only. Verify every archived entry by CRC32 and digest."""
from pathlib import Path
import hashlib,zipfile,json,cv2,numpy as np
D=Path(__file__).resolve().parents[1]
def sha(fp):
 h=hashlib.sha256()
 while (b:=fp.read(1048576)):h.update(b)
 return h.hexdigest()
dest=D/'Delivery/基石少女-V52.10-Blender选型工程.zip'
files=[D/'README.md',D/'Blender/V52.10-基石少女.blend']
for p,ext in [('Audit','json csv'),('Mapping','json'),('Tools','py html js ps1'),('References','b64 png'),('Review/Study','webp'),('Review/Studio','webp'),('Delivery','html png')]:
 files.extend(f for f in (D/p).iterdir() if f.is_file() and f.suffix[1:]in ext.split())
info={};check=json.loads((D/'Audit/check10.json').read_bytes())
assert check['ok'] and len([f for f in files if f.suffix=='.webp'])==448
for f in files:
 if f.suffix=='.webp':
  img=cv2.imdecode(np.frombuffer(f.read_bytes(),np.uint8),cv2.IMREAD_UNCHANGED)
  assert img is not None and img.shape[2] in (3,4) and (img.shape[2]==3 or img[:,:,3].max()>200) and img.std()>5,f
with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
 for f in sorted(files):
  assert not f.is_symlink() and f.resolve().is_relative_to(D)
  n=f.relative_to(D.parent).as_posix()
  with f.open('rb')as fp:info[n]=[f.stat().st_size,sha(fp)]
  if f.suffix=='.blend':assert info[n][1]==check['sha256']
  z.write(f,n,compress_type=zipfile.ZIP_STORED if f.suffix in ['.webp','.png','.blend']else zipfile.ZIP_DEFLATED)
 z.writestr('V52.10/manifest.json',json.dumps(info,ensure_ascii=False,indent=1).encode('utf8'))
with zipfile.ZipFile(dest)as z:
 assert z.testzip() is None and json.loads(z.read('V52.10/manifest.json'))==info
 for n,(size,h)in info.items():
  with z.open(n)as fp:assert z.getinfo(n).file_size==size and sha(fp)==h
with dest.open('rb')as fp:print('Verified',len(info),dest.stat().st_size,sha(fp))
