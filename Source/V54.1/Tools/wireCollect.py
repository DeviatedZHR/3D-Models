from pathlib import Path
import os,json,re,datetime
T=Path(__file__).resolve().parents[1]/'Temp'
R=T.parent.parent
def scan(root):
 rows=[];skipped=[]
 def walk(path):
  try:
   with os.scandir(path) as dirs:
    for d in dirs:
     try:
      stat=d.stat(follow_symlinks=False)
      if stat.st_file_attributes & 1024:skipped.append(d.path);continue
      if d.is_dir(follow_symlinks=False):walk(d.path)
      elif d.is_file(follow_symlinks=False):rows.append([d.path[len(str(R))+1:].replace('\\','/'),stat.st_size,int(stat.st_mtime)])
     except OSError as err:skipped.append(str(err))
  except OSError as err:skipped.append(str(err))
 walk(str(root))
 return rows,skipped
V=sorted([f for f in R.iterdir()if re.fullmatch(r'V5[1234](?:\.\d+)?',f.name)],key=lambda p:list(map(int,p.name[1:].split('.'))))
tables={}
for root in [R/'工程管理',R/'3D角色网页',*V]:
 rows,no=scan(root)
 print(root.name,len(rows),round(sum(t[1]for t in rows)/2**30,3),len(no),flush=True)
 tables[root.name]=dict(rows=rows,skipped=no)
(T/'wireMeta.json').write_text(json.dumps(tables,ensure_ascii=False),'utf8')

