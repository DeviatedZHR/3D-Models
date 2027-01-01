"""Build a complete local ZIP and two complementary ZIPs, verify both representations in a new tree."""
import datetime as dt, json, hashlib,zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def walk(p):
 for q in sorted(p.iterdir()):
  if q.is_symlink()or q.name in {'__pycache__','Scratch','Retest','.git','SHA256SUMS.txt'}:continue
  if q.is_dir():yield from walk(q)
  elif q.suffix.lower() not in {'.log','.tmp','.pyc','.blend1','.zip'}:yield q
def write(stem,files):
 zfile=root/('基石少女-V45-'+stem+'.zip')
 with zipfile.ZipFile(zfile,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  for f in files:
   store=f.suffix in {'.png','.jpg','.mp4','.gz','.webp','.blend','.npz'}
   z.write(f,f.relative_to(root.parent).as_posix(),compress_type=zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED)
 print(zfile.name,zfile.stat().st_size,flush=True)
 return zfile
if __name__=='__main__':
 target=root/'Scratch'/('Retest_'+dt.datetime.now().strftime('%H%M%S'))
 target.mkdir(parents=True,exist_ok=False)
 out=target/'Receipts';out.mkdir()
 paths=list(walk(root))
 sums={f.relative_to(root.parent).as_posix():sha(f)for f in paths}
 m=root/'SHA256SUMS.txt'
 m.write_text(''.join(v+'  '+k[4:]+'\n'for k,v in sums.items()),'utf8')
 paths.append(m);sums['V45/'+m.name]=sha(m)
 whole=write('完整独立归档',paths)
 with zipfile.ZipFile(whole)as z:
  assert set(z.namelist())==set(sums)
  z.extractall(target)
 assert all(sha(target/n)==sig for n,sig in sums.items())
 print('extracted',target,len(paths),flush=True)
 dual=write('Blender双版',[f for f in paths if f.suffix=='.blend'])
 web=write('网页与验收',[f for f in paths if f.suffix!='.blend'])
 seen=set()
 for p in (dual,web):
  with zipfile.ZipFile(p)as z:
   for n in z.namelist():
    assert n not in seen
    with z.open(n)as data:assert hashlib.file_digest(data,'sha256').hexdigest()==sums[n]
    seen.add(n)
 assert seen==set(sums)
 report=dict(extracted=target.name,entries=len(sums),bytes=sum(f.stat().st_size for f in paths),all_sha256_identical=True,split_sha256_identical=True,archives={x.name:dict(bytes=x.stat().st_size,sha256=sha(x))for x in [whole,dual,web]})
 (out/'archive.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
 print(report)
