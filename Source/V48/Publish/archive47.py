"""Build isolated local release, web-only edition and smaller source zip."""
from pathlib import Path
import datetime as dt,sys,json,hashlib,zipfile,os
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Site'))
from restore_http import pairs,restore
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def files(p):
 for f in sorted(p.iterdir()):
  if f.is_symlink() or f.name in {'__pycache__','Scratch','Retest','.git','SHA256SUMS.txt','TempEdge','Trial','Debug','cache'}:continue
  if f==root/'Validation/legacy-fit.json':continue
  if f.is_dir():yield from files(f)
  elif f.suffix.lower() not in {'.tmp','.log','.pyc','.blend1','.zip','.bak','.part','.001','.002'} and not f.name.startswith('temp_'):yield f
def archive(label):
 return root/('基石少女-V47-'+label+'.zip')
def write(label,paths):
 target=archive(label)
 with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  for f in paths:
   store=f.suffix.lower() in {'.png','.jpg','.mp4','.gz','.webp','.blend','.npz'}
   z.write(f,f.relative_to(root.parent).as_posix(),compress_type=zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED)
 print(target.name,target.stat().st_size,flush=True)
 return target
def compact():
 web=root/'Site';skip=set()
 for t,b in pairs(web):
  assert t.read_bytes()==b
  skip.add(t)
 print('Deduplicated',len(skip),sum(x.stat().st_size for x in skip),flush=True)
 site=write('网页工程',[f for f in files(web)if f not in skip])
 target=root/'Scratch'/'WebZip';target.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(site)as z:z.extractall(target)
 restore(target/'V47/Site')
 assert all(sha(target/f.relative_to(root.parent))==sha(f)for f in files(web))
 print('web compact reconstruction SHA256 passed',flush=True)
if __name__=='__main__'and 'web'in sys.argv:compact()

def finish():
 target=root/'Scratch'/'Recheck'
 target.mkdir(parents=True,exist_ok=False)
 out=target/'Receipts';out.mkdir()
 paths=list(files(root))
 sums={f.relative_to(root.parent).as_posix():sha(f)for f in paths}
 m=root/'SHA256SUMS.txt'
 m.write_text(''.join(v+'  '+k[4:]+'\n'for k,v in sums.items()),'utf8')
 paths.append(m);sums['V47/'+m.name]=sha(m)
 web=archive('网页工程')
 project=write('工程与验收',[f for f in paths if f.suffix!='.blend' and 'Site'!=f.relative_to(root).parts[0]])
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
 for f in files(root/'Site'):
  n=f.relative_to(root.parent).as_posix()
  assert sha(root/'Scratch'/'WebZip'/n)==sums[n]
  seen.add(n)
 assert seen==set(sums)
 assert sha(root/'Scratch'/'MasterParts'/'V47'/'基石少女-V47-制作母版.blend')==sums['V47/基石少女-V47-制作母版.blend']
 report=dict(extracted=target.name,entries=len(sums),bytes=sum(f.stat().st_size for f in paths),all_sha256_identical=True,project_plus_blends_and_rehydrated_web_sha256_identical=True,master_join_verified=True,archives={x.name:dict(bytes=x.stat().st_size,sha256=sha(x))for x in [whole,project,web,archive('母版分卷1'),archive('母版分卷2')]+blend})
 (out/'archive.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
 print(report['entries'],report['bytes'],'OK',flush=True)
if __name__=='__main__' and 'finish'in sys.argv:finish()
