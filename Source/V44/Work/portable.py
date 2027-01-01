from pathlib import Path
import zipfile,hashlib
p=Path(__file__).resolve().parent
root=p.parent
f=next(root.glob('*独立归档.zip'))
with zipfile.ZipFile(f) as z:
 m=z.read('V44/SHA256SUMS.txt').decode('utf8').splitlines()
 a=root/'基石少女-V44-工程与验收.zip'
 with zipfile.ZipFile(a,'w',compresslevel=4,compression=zipfile.ZIP_DEFLATED) as b:
  keep=[s for s in m if not s.endswith('.mp4')]
  for line in keep:
   key,n=line.split('  ',1)
   src=root/n
   assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()==key
   b.write(src,'V44/'+n,compress_type=z.getinfo('V44/'+n).compress_type)
  b.writestr('V44/SHA256SUMS.txt',chr(10).join(keep)+chr(10))
  b.writestr('V44/视频附件清单.txt','工程包可以单独使用。四段 MP4 录像作为独立附件提供，均无需参与网页或 Blender 运行。若要与本机整包相同的目录布局，请将四个附件放在与本说明相同的目录中。以下是对应 SHA-256 值。'+chr(10)+chr(10).join(x for x in m if x.endswith('.mp4')))
 print(a,a.stat().st_size,flush=True)
 assert a.stat().st_size<536870912
 with zipfile.ZipFile(a) as b:
  for line in keep:
   key,n=line.split('  ',1)
   assert hashlib.file_digest(b.open('V44/'+n),'sha256').hexdigest()==key,n
  assert b.read('V44/视频附件清单.txt').decode('utf8').count('.mp4')==4
  print('All',len(keep),'payloads identical to extracted and tested original')
