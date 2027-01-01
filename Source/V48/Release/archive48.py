"""Build isolated local release, web-only edition and smaller source zip."""
from pathlib import Path
import datetime as dt,sys,json,hashlib,zipfile,os
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Site'))

def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def files(p):
 for f in sorted(p.iterdir()):
  if f.is_symlink() or f.name in {'__pycache__','Scratch','Retest','.git','SHA256SUMS.txt','TempEdge','Trial','Debug','cache'}:continue
  if f==root/'Validation/legacy-fit.json' or f==root/'基石少女-V48-交付索引.html':continue
  if f.is_dir():yield from files(f)
  elif f.suffix.lower() not in {'.tmp','.log','.pyc','.blend1','.zip','.bak','.part','.001','.002','.out','.err'} and not f.name.startswith('temp_'):yield f
def archive(label):
 return root/('基石少女-V48-'+label+'.zip')
def write(label,paths):
 target=archive(label)
 if target.exists():
  with zipfile.ZipFile(target)as z:
   assert set(z.namelist())=={f.relative_to(root.parent).as_posix()for f in paths}
   assert all(sha(root.parent/n)==hashlib.sha256(z.read(n)).hexdigest()for n in z.namelist())
  return target
 with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  for f in paths:
   store=f.suffix.lower() in {'.png','.jpg','.mp4','.gz','.webp','.blend','.npz'}
   z.write(f,f.relative_to(root.parent).as_posix(),compress_type=zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED)
 print(target.name,target.stat().st_size,flush=True)
 return target
def finish():
 target=root/'Scratch'/'Isolated'
 target.mkdir(parents=True,exist_ok=False)
 out=target/'Receipts';out.mkdir()
 paths=list(files(root))
 sums={f.relative_to(root.parent).as_posix():sha(f)for f in paths}
 m=root/'SHA256SUMS.txt'
 m.write_text(''.join(v+'  '+k[4:]+'\n'for k,v in sums.items()),'utf8')
 paths.append(m);sums['V48/'+m.name]=sha(m)
 web=archive('网页工程')
 blend=[x for x in paths if x.suffix=='.blend']
 assert len(blend)==2
 seen={x.relative_to(root.parent).as_posix() for x in blend}
 extras={}
 for f in paths:
  k=f.relative_to(root).parts[0]
  if k=='Site' or f in blend:continue
  group='动作与求解包' if k in ['SolverOutput','Baseline','Anatomy','Research','Check','Overhead'] else '验收与实渲' if k in ['Quality','Film','Show','Validation','QA','Blind'] else '工程与重算'
  extras.setdefault(group,[]).append(f)
 parts=[write(label,group)for label,group in extras.items()]
 for pack in parts:
  with zipfile.ZipFile(pack)as z:
   for n in z.namelist():
    assert n not in seen
    with z.open(n)as data:assert hashlib.file_digest(data,'sha256').hexdigest()==sums[n]
    seen.add(n)
 from restore_http import pairs
 with zipfile.ZipFile(web)as z:
  for n in z.namelist():
   assert n not in seen
   with z.open(n)as data:assert hashlib.file_digest(data,'sha256').hexdigest()==sums[n],n
   seen.add(n)
 for f,b in pairs(root/'Site'):
  n=f.relative_to(root.parent).as_posix()
  assert n not in seen and hashlib.sha256(b).hexdigest()==sums[n],n
  seen.add(n)
 assert seen==set(sums)
 whole=write('完整独立归档',paths)
 with zipfile.ZipFile(whole)as z:
  assert len(z.namelist())==len(sums) and set(z.namelist())==set(sums)
  z.extractall(target)
 assert all(sha(target/n)==sig for n,sig in sums.items())
 print('extracted',target,len(paths),flush=True)
 report=dict(extracted=target.name,entries=len(sums),bytes=sum(f.stat().st_size for f in paths),all_sha256_identical=True,project_plus_blends_and_rehydrated_web_sha256_identical=True,archives={x.name:dict(bytes=x.stat().st_size,sha256=sha(x))for x in [whole,web]+parts+blend})
 (out/'archive.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
 print(report['entries'],report['bytes'],'OK',flush=True)
if __name__=='__main__' and 'finish'in sys.argv:finish()
