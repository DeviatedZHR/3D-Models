"""Create the standalone double-click release. Verify HTTP reconstruction from a fresh directory."""
import sys,collections,zipfile,hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent;site=root/'Site'
sys.path.insert(0,str(site))
from restore_http import frames,restore
def digest(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish():
 hashes={k for k,v in frames(site)}
 skip=set();index=collections.defaultdict(list)
 for f in sorted((site/'assets').rglob('*')):
  if not f.is_file():continue
  h=digest(f)
  if h in hashes:skip.add(f);index[h].append(f.relative_to(site/'assets').as_posix())
 (site/'restore_http.json').write_text(json.dumps(index,ensure_ascii=False,indent=1),'utf8')
 files=[f for f in sorted(site.rglob('*'))if f.is_file()and '__pycache__'not in f.parts and f.suffix!='.pyc']
 out=root/'基石少女-V48-网页工程.zip'
 with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  for f in files:
   if f not in skip:z.write(f,f.relative_to(root.parent).as_posix())
 print('Packed',out.stat().st_size,'bytes. Copies removed',len(skip),flush=True)
 assert out.stat().st_size<525000000
 base=p/'Scratch'/'WebZip48'
 base.mkdir(exist_ok=False,parents=True)
 with zipfile.ZipFile(out)as z:z.extractall(base)
 dst=base/'V48'/'Site'
 assert restore(dst)==len(skip)
 assert {f.relative_to(site):digest(f)for f in files}=={f.relative_to(dst):digest(f)for f in dst.rglob('*')if f.is_file()}
 report=dict(archive=out.name,bytes=out.stat().st_size,sha256=digest(out),restored=len(skip),total=len(files),identical=True)
 (p/'WebZip48.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
 print(report)
if __name__=='__main__':publish()
