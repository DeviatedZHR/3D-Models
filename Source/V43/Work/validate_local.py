from pathlib import Path
import zipfile,hashlib,re,os,json,sys
from urllib.parse import unquote
d=Path(__file__).resolve().parent
os.chdir(d.parent)
test=d/'Scratch/FinalZip'
with zipfile.ZipFile('基石少女-V43-独立归档.zip') as z:
 for n in z.namelist():
  assert n.startswith('V43/') and '..' not in n and not n.startswith('/')
 z.extractall(test)
tree=test/'V43'
for line in (tree/'SHA256SUMS.txt').read_text('utf8').splitlines():
 h,file=line.split('  ',1)
 assert hashlib.sha256((tree/file).read_bytes()).hexdigest()==h,file
for name in ['Review/Index.html','Review/Motion.html','Collar/report.html','Site/index.html','Site/mascot.html']:
 f=tree/name
 a=re.findall(r'(?:src|href)="([^"]+)"',f.read_text('utf8'))
 bad=[]
 for i in a:
  if i.startswith(('data:', '#','http','javascript:')):continue
  path=unquote(i.split('?',1)[0].split('#',1)[0])
  if path and not (f.parent/path).is_file():bad.append(i)
 print(name,len(a),bad)
for n in ['index','mascot']:
 s=(tree/'Site'/(n+'.html')).read_text('utf8')
 hook=(tree/'Work'/'hook.js').read_text()
 s=s.replace('<head>','<head><script>let seed=4321; Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)</script>').replace('</body>','<script>'+hook+(tree/'Work/ui-check.js').read_text('utf8')+'</script></body>')
 (tree/'Site'/(n+'test.html')).write_text(s,'utf8')
print('Archive integrity verified')
