from pathlib import Path
import hashlib,zipfile,json,collections,os
T=Path(__file__).resolve().parents[1]/'Temp';R=T.parent.parent
M=R/'工程管理/Milestones-20261230'
A=json.loads((M/'models.json').read_bytes());D=json.loads((M/'sources.json').read_bytes())
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
files=collections.defaultdict(dict)
for p,(h,z,name)in A['models'].items():files[z][name]=(p,h)
zs={**A['existing_zips'],**{k:i[0]for k,i in A['added'].items()}}
entries={};models={}
for z,h in zs.items():
 p=R/z
 if not p.is_file():entries[z]={'missing':True};continue
 hr=sha(p);entries[z]=dict(size=p.stat().st_size,match=h==hr,sha256=hr)
 print(z,h==hr,len(files[z]),flush=True)
 with zipfile.ZipFile(p,'r')as arc:
  for name,(k,digest)in files[z].items():
   file=R/k
   try:
    with arc.open(name)as f:ah=hashlib.file_digest(f,'sha256').hexdigest()
    ph=sha(file) if file.is_file() else None
    models[k]=dict(size=arc.getinfo(name).file_size,archive=z,member=name,archived_valid=digest==ah,local_valid=digest==ph,local_sha=ph)
   except Exception as e:models[k]=dict(error=str(e))
print('total',len(entries),len(models),len(files))
(T/'wireConfirm.json').write_text(json.dumps(dict(zips=entries,models=models),ensure_ascii=False,indent=1),'utf8')

