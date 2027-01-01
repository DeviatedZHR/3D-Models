from pathlib import Path
import zipfile as z, hashlib, sys, os
p=Path(__file__).resolve().parent;root=p.parent
os.chdir(root)
mini='web' in sys.argv
def keep(f):
 if 'Scratch' in f.parts or '__pycache__' in f.parts:return False
 if f.suffix in ['.log','.blend1','.bak','.zip']:return f.parts[0]=='AB' and f.suffix=='.log'
 if f.as_posix() in ['Review/C/shots.json','Review/C/shots2.json','Work/extra.py','Work/views.json']:return False
 if 'Test' in f.parts and 'Review'in f.parts:return False
 if f.parts[0]=='Work':return f.name in ['gallery.html','preview.html'] or f.suffix in ['.py','.js','.mjs','.ps1','.json','.css','.md']
 return True
files=[f for f in Path('Site').rglob('*') if f.is_file()]+[Path('基石少女-V43-启动与API.md')]
if mini:files+=[Path('Work')/f for f in ['release.py','play.py','bundle.py']]
else:
 for folder in ['Work','Wings','Review','AB','Collar','Export','Rebuild']:
  files.extend(f for f in Path(folder).rglob('*') if f.is_file() and keep(f))
 files+=list(Path('.').glob('*.blend'))+list(Path('.').glob('*.mp4'))+[Path('归档索引.md'),Path('基石少女-V43-同帧对照.png')]
 assert all(q.is_file()for q in files)and len(list(Path('.').glob('*.blend')))==2
 assert Path('Review/Index.html') in files and Path('Wings/基石少女-V43-光羽与银发环拍.mp4') in files
name=Path('基石少女-V43-'+('ThreeJS工程' if mini else '独立归档')+'.zip')
d='V43/'
rec=[]
with z.ZipFile(name,'w',z.ZIP_DEFLATED,compresslevel=5)as arch:
 for f in sorted(files):
  rec.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.as_posix())
  arch.write(f,d+f.as_posix(),compress_type=z.ZIP_STORED if f.suffix in ['.png','.npz','.mp4','.webp','.gz','.jpg']else z.ZIP_DEFLATED)
 arch.writestr(d+'SHA256SUMS.txt','\n'.join(rec)+'\n')
with z.ZipFile(name)as arch:
 assert len(arch.namelist())==len(set(arch.namelist()))
 for row in rec:
  h,fn=row.split('  ',1)
  assert hashlib.sha256(arch.read(d+fn)).hexdigest()==h,fn
 if mini:arch.extractall(p/'Scratch/Independent')
print(name,len(files),name.stat().st_size,hashlib.sha256(name.read_bytes()).hexdigest())

