from archive48 import root,zipfile,sha,hashlib,json
from restore_master import restore
src=next(root.glob('*制作母版.blend'))
manifest={src.name:sha(src)}
work=root/'Scratch'/'MasterParts';work.mkdir(exist_ok=False,parents=True)
with src.open('rb')as f:
 for i in [1,2]:
  name=src.name+'.00'+str(i)
  b=f.read((src.stat().st_size+1)//2)
  manifest[name]=hashlib.sha256(b).hexdigest()
  target=root/('基石少女-V48-母版分卷'+str(i)+'.zip')
  with zipfile.ZipFile(target,'x')as z:
   z.writestr('V48/'+name,b)
   if i==2:
    z.writestr('V48/master-parts.json',json.dumps(manifest,ensure_ascii=False,indent=1))
    z.write(root/'Release/restore_master.py','V48/restore_master.py')
    z.writestr('V48/母版合并.txt','把分卷1、分卷2解压到同一目录，进入 V48 执行 python restore_master.py 。建议使用 Python 3.11 或更高。可选用 7-Zip 合并 .001 与 .002。完整独立归档和工作区的母版无需合并。')
  del b
h=hashlib.sha256()
for k in [1,2]:
 with zipfile.ZipFile(root/('基石少女-V48-母版分卷'+str(k)+'.zip'))as z:
  with z.open('V48/'+src.name+'.00'+str(k))as f:
   while v:=f.read(4*1024**2):h.update(v)
assert h.hexdigest()==manifest[src.name]
(root/'Release/master-parts.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1),'utf8')
print('Master merged & verified in memory',h.hexdigest())
