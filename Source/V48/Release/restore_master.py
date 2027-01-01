"""Restore a byte-exact master from both privately stored zip volumes after extracting to a shared directory."""
import hashlib,json,shutil
from pathlib import Path
def restore(folder):
 name='基石少女-V48-制作母版.blend'
 target=folder/name
 def digest(p):
  with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
 expected=json.loads((folder/'master-parts.json').read_bytes())
 parts=[folder/(name+'.001'),folder/(name+'.002')]
 assert all(digest(p)==expected[p.name] for p in parts)
 if not target.exists():
  with target.open('xb')as w:
   for p in parts:
    with p.open('rb')as src:shutil.copyfileobj(src,w,1024*1024)
 if digest(target)!=expected[name]:raise ValueError('Master checksum does not match. Existing file was not overwritten.')
 print('Master SHA256 verified',expected[name])
if __name__=='__main__':restore(Path(__file__).resolve().parent)
