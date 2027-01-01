from archive47 import root,zipfile,sha,hashlib,json
from restore_master import restore
src=next(root.glob('*制作母版.blend'))
manifest={src.name:sha(src)}
work=root/'Scratch'/'MasterParts';work.mkdir(exist_ok=False,parents=True)
with src.open('rb')as f:
 for i in [1,2]:
  name=src.name+'.00'+str(i)
  b=f.read((src.stat().st_size+1)//2)
  manifest[name]=hashlib.sha256(b).hexdigest()
  target=root/('基石少女-V47-母版分卷'+str(i)+'.zip')
  with zipfile.ZipFile(target,'x')as z:
   z.writestr('V47/'+name,b)
   if i==2:
    z.writestr('V47/master-parts.json',json.dumps(manifest,ensure_ascii=False,indent=1))
    z.write(root/'Publish/restore_master.py','V47/restore_master.py')
    z.writestr('V47/母版合并.txt','把分卷1、分卷2解压到同一目录，进入 V47 执行 python restore_master.py 。建议使用 Python 3.11 或更高。可选用 7-Zip 合并 .001 与 .002。完整独立归档和工作区的母版无需合并。')
  del b
  with zipfile.ZipFile(target)as z:z.extractall(work)
restore(work/'V47')
(root/'Publish/master-parts.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1),'utf8')
