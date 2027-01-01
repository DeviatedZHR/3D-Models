"""Exercise extracted entry points with the production runtime, verify linked resources."""
from pathlib import Path
import html,re,hashlib,subprocess,json,sys
from urllib.parse import unquote,urlsplit
p=Path(__file__).resolve().parent
s=p/'Scratch'
web='web' in sys.argv
folder=s/('SiteZip' if web else 'FinalZip')/'V44'
def sha(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
lines=(folder/'SHA256SUMS.txt').read_text('utf8').splitlines()
for line in lines:
 h,n=line.split('  ',1)
 assert sha(folder/n)==h,n
for f in (folder/'Site').rglob('*.html'):
 if 'Classic'in str(f):continue
 for n in re.findall('(?:src|href)="([^"]+)"',f.read_text('utf8')):
  if n.startswith(('http','data:','#','?','mailto:')):continue
  location=f.parent/unquote(urlsplit(n).path)
  assert location.is_file(),n
ids=['lab','mini','full','turn']
if not web:
 page=(folder/'Review/Index.html').read_text('utf8');assert '@@'not in page
 for row in json.loads((folder/'Work/views44.json').read_bytes()):
  for d in ('Master','B','C'):assert (folder/'Review'/d/(row['id']+'.png')).stat().st_size>1000
tests={}
for key in ids:
 t='mascot' if key=='mini' else 'index'
 src=(folder/'Site'/(t+'.html')).read_text('utf8')
 hook=(p/'hook.js').read_text('utf8').replace('../Work/gate.js','./check-gate.js')
 payload=(p/(key+'tt.html')).read_text('utf8').split('async function go(app,p){')[-1].split('</script>')[0]
 x=src.replace('<head>','<head><script>let seed=4321;Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)</script>').replace('</body>',f'<script>{hook}\nasync function go(app,p){{'+payload+'</script></body>')
 f=folder/'Site'/(key+'-check.html')
 (f.parent/'check-gate.js').write_bytes((p/'gate.js').read_bytes())
 f.write_text(x,'utf8')
 job=('web' if web else 'final')+key
 page=f.relative_to(p.parent).as_posix()+'?probe=1'+('&'+key+'=1' if key in ['full','turn'] else '')
 subprocess.run(['pwsh','-NoProfile','-Command',f"& ./Work/edge.ps1 '{page}' {job} '--window-size=1180,866'"],check=True)
 text=(s/(job+'.out')).read_text(errors='ignore')
 if 'RESULT'not in text:raise RuntimeError(text[-300:])
 a=json.loads(html.unescape(text.split('RESULT',1)[1].split('ENDRESULT')[0]))
 assert not a['error'],a['error'];tests[key]=len(a['tests'])
 print(job,tests[key],flush=True)
if not web:
 subprocess.run([sys.executable,str(p/'httpcheck.py'),'--zip'],check=True)
 for job in ['ziphttpindex','ziphttpmascot']:
  text=(s/(job+'.out')).read_text(errors='ignore')
  a=json.loads(html.unescape(text.split('RESULT',1)[1].split('ENDRESULT')[0]))
  assert not a['error'],a['error'];tests[job]=len(a['tests'])
 print('HTTP OK')
(p.parent/'Review'/('WebReceipt.json'if web else 'ArchiveReceipt.json')).write_text(json.dumps(dict(files=len(lines),sha256=True,tests=tests)))