from pathlib import Path
import hashlib,json,collections,zipfile,sys,re,struct,os
root=Path(__file__).resolve().parents[1];os.chdir(root)
header='基石少女-V41-'
doc=Path(header+'启动与复测.md')
project=Path('Project')
base=project/'Assets/Keystone'
src=base/'Source'
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as fp:
  for x in iter(lambda:fp.read(1024*1024),b''):h.update(x)
 return h.hexdigest()
def tree(p):return sorted(f for f in Path(p).rglob('*')if f.is_file()and'__pycache__'not in f.parts)
orig=next(x for x in Path('..').glob('*V40-Unity导出包.zip'))
with zipfile.ZipFile(orig)as z:
 for f in tree(src):
  if f.suffix=='.meta':continue
  link=[k for k in z.namelist() if k.endswith(f.relative_to(src).as_posix())]
  if len(link)>1:link=[k for k in link if Path(k).name==f.name and Path(k).parent.name==f.parent.name]or[k for k in link if Path(k).name==f.name]
  assert len(link)==1 and hashlib.sha256(z.read(link[0])).hexdigest()==digest(f),(f,link)
gid={}
for f in base.rglob('*.meta'):
 s=f.read_text('utf-8-sig');g=re.search('^guid: ([a-f0-9]{32})',s,re.M)[1]
 assert Path(str(f)[:-5]).exists() and g not in gid,str(f)
 gid[g]=f
for f in base.rglob('*'):
 if f.suffix in ('.mat','.prefab','.unity'):
  for g in re.findall(r'guid: ([a-f0-9]{32})',f.read_text('utf-8-sig')):assert g in gid,(g,f)
assert len(list(base.rglob('*.mat')))==128
assert len(list(src.glob('*.fbx')))==10
assert not list(base.rglob('*LOD1*'))
s=json.loads(Path('Work/Truth/summary.json').read_text())
assert digest(base/'Truth/Editor/V40Truth.bytes')==s['sha']
assert digest(src/'Full.fbx')==s['FullFBX']
assert digest(Path('..')/s['source'])==s['sourceSha']
for n in ['Views','Sequence','Close']:
 assert (base/'Config'/(n+'.json')).read_bytes()==(base/'Display/Resources/Keystone41/Views'/(n+'.json')).read_bytes()
print('Meta',len(gid),'shader/material and scene references resolved. V40 source files byte-identical.',flush=True)
def write_zip(archive,files):
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True)as z:
  sums={}
  for f,key in files.items():
   assert not key.startswith('/') and '..'not in Path(key).parts and key not in sums
   sums[key]=digest(f)
   z.write(f,key,compress_type=zipfile.ZIP_STORED if f.suffix.lower()in ('.png','.mp4','.jpg','.blend')else zipfile.ZIP_DEFLATED)
  z.writestr('SHA256SUMS.txt',''.join(f'{h}  {k}\n'for k,h in sums.items()).encode())
 with zipfile.ZipFile(archive)as z:
  assert z.testzip()is None
  for k,h in sums.items():assert hashlib.sha256(z.read(k)).hexdigest()==h
 print(archive,len(sums),archive.stat().st_size,digest(archive),flush=True)
pkg=[doc]+tree('Tools')+tree(project/'Assets')+tree(project/'Packages')+tree(project/'ProjectSettings')
if sys.argv[-1]=='project':
 write_zip(Path(header+'UnityURP工程.zip'),{f:f.as_posix()for f in pkg})
else:
 v=Path(header+'原速动作对照.mp4')
 assert json.loads(Path('Work/review_movie.json').read_text())['sha256']==digest(v)
 files=pkg+[v,Path(header+'迁移验收.html')]+tree('Work/Truth')+tree('Review/garment')
 for f in tree('Work/Garment')+tree('Work/Look'):
  if len(f.parts)==3 and f.suffix in ('.py','.md','.json'):files.append(f)
 files+=[Path('Review')/f for f in ['clips.html','looks.html','garment-links.html','garment.html']]+[Path('Work/Look/frames/hero1.png'),Path('Work/README.md')]
 files+=[x for x in Path('Work').glob('*')if x.suffix.lower()in('.ps1','.py','.cs')or x.name in ('anchorB.json','review_movie.json','offline.json','testclip.log','videoqa.jpg')]
 files=[k for k in files if k.suffix!='.log' or k.name=='testclip.log']
 files+=[Path('Work/V40/Editor/KeystoneClips.cs'),Path('Work/V40/基石少女-V40-Unity迁移说明.md')]
 fdict={f:'V41/'+f.as_posix()for f in files}
 for f in Path('..').glob('基石少女-V40-*.blend'):fdict[f]=f.name
 assert sum(1 for f in fdict if f.suffix=='.blend')==2
 write_zip(Path(header+'独立归档.zip'),fdict)
