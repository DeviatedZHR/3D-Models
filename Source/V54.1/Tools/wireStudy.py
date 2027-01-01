from pathlib import Path
import hashlib,os,io,json,zipfile,collections,concurrent.futures
T=Path(__file__).resolve().parents[1]/'Temp';R=T.parent.parent
tables=json.loads((T/'wireMeta.json').read_bytes())
files={}
for k in ['V53.15','V53.16','V54.1']:
 for name,sz,mt in tables[k]['rows']:
  if name.endswith('.blend') or ('/Temp/study' in name and name.endswith('.npz')and len(name.split('/'))==4):
   files[name]=sz
def worker(row):
 name,sz=row
 p=R/name
 try:
  if p.suffix=='.blend':
   with p.open('rb')as h:d=hashlib.file_digest(h,'sha256').hexdigest()
   return [sz,d,{}]
  b=p.read_bytes()
  if len(b)!=sz:return ['changed',len(b)]
  z=zipfile.ZipFile(io.BytesIO(b))
  return [sz,hashlib.sha256(b).hexdigest(),{n:[z.getinfo(n).file_size,hashlib.sha256(z.read(n)).hexdigest()] for n in z.namelist()}]
 except Exception as e:return ['error',str(e)]
keys=sorted(files,key=lambda n:(not n.endswith('.blend'),n))
data={}
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
 for i,y in enumerate(pool.map(worker,[(k,files[k])for k in keys])):
  data[keys[i]]=y
  if i%1500==0 or i<16:print(i,keys[i],str(y)[:40],flush=True)
(T/'wireStudyHashes.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
print(len(data))

