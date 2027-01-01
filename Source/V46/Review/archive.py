"""V46. Build a self-contained zip and its project-only companion, then verify extracted bytes."""
import datetime as dt, json, hashlib, zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def walk(p):
 for q in sorted(p.iterdir()):
  if q.is_symlink() or q.name in {'__pycache__','Scratch','Retest','.git','SHA256SUMS.txt','TempEdge'}:continue
  if q.is_dir():yield from walk(q)
  elif q.suffix.lower() not in {'.log','.tmp','.pyc','.blend1','.zip','.bak'} and not q.name.startswith('temp_'):yield q
def write(stem,files):
 zfile=root/('基石少女-V46-'+stem+'.zip')
 with zipfile.ZipFile(zfile,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for f in files:
   store=f.suffix.lower() in {'.png','.jpg','.mp4','.gz','.webp','.blend','.npz'}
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
 paths.append(m);sums['V46/'+m.name]=sha(m)
 project=write('工程与验收',[f for f in paths if f.suffix!='.blend'])
 whole=write('完整独立归档',paths)
 with zipfile.ZipFile(whole)as z:
  assert len(z.namelist())==len(sums) and set(z.namelist())==set(sums)
  z.extractall(target)
 assert all(sha(target/n)==sig for n,sig in sums.items())
 print('extracted',target,len(paths),flush=True)
 blend=[x for x in paths if x.suffix=='.blend']
 assert len(blend)==2
 seen={x.relative_to(root.parent).as_posix() for x in blend}
 with zipfile.ZipFile(project)as z:
  for n in z.namelist():
   assert n not in seen
   with z.open(n)as data:assert hashlib.file_digest(data,'sha256').hexdigest()==sums[n]
   seen.add(n)
 assert seen==set(sums)
 report=dict(extracted=target.name,entries=len(sums),bytes=sum(f.stat().st_size for f in paths),all_sha256_identical=True,project_plus_blends_sha256_identical=True,archives={x.name:dict(bytes=x.stat().st_size,sha256=sha(x))for x in [whole,project]+blend})
 (out/'archive.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
 print(report)

