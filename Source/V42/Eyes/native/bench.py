
from pathlib import Path
import os,sys,json,base64,html,re,subprocess,tempfile,time,hashlib,shutil
p=Path(__file__).resolve().parent
v42=p.parents[1];d=v42/'Review'/'B';d.mkdir(exist_ok=True,parents=True)
src=next((v42.parent/'3D角色网页').glob('*V41-互动测试.html'))
s=src.read_text('utf8')
shots=json.loads((v42/'Work/views.json').read_text('utf8'))
out=open(p/'bench_log.txt','a',encoding='utf8')
perf='perf' in sys.argv
edge=Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'
def batch(views):
 with tempfile.TemporaryDirectory(dir=p,prefix='local_v41_',ignore_cleanup_errors=True)as temp:
  t=Path(temp);f=t/'probe.html';cache=t/'data'
  config={'views':views,'perf':perf}
  probe=(p/'probe.js').read_text('utf-8-sig').replace('__CFG__',json.dumps(config))
  start=s.rindex('start();')
  (t/'delay.js').write_text('if (!window.__done) loadAgain();')
  f.write_text(s[:start]+probe+s[start+len('start();'):],'utf8')
  args=[str(edge),'--headless=new','--use-angle=d3d11','--disable-extensions','--enable-precise-memory-info','--disable-background-networking','--no-first-run','--no-default-browser-check','--user-data-dir='+str(cache),'--dump-dom']
  if not perf or 'virtual' in sys.argv:args+=['--virtual-time-budget=60000']
  args+=[f.as_uri()]
  tic=time.perf_counter()
  cmd=['powershell.exe','-NoProfile','-NonInteractive','-Command',"$pf=Start-Process -FilePath '"+args[0]+"' -ArgumentList @('"+"','".join(args[1:])+"') -WindowStyle Hidden -RedirectStandardOutput '"+str(t/'dump.htm')+"' -RedirectStandardError '"+str(t/'stderr.txt')+"' -PassThru; if(-not $pf.WaitForExit(88000)){exit 5};Start-Sleep -Milliseconds 260"]
  subprocess.run(cmd,timeout=115,check=True)
  elapsed=time.perf_counter()-tic
  x=(t/'dump.htm').read_text('utf8',errors='ignore')
  mt=re.search('<pre id="result">(.*?)</pre>',x,re.DOTALL)
  if not mt:
   print('fail',len(x), x[-400:],(t/'stderr.txt').read_text(errors='ignore')[-300:]);raise RuntimeError('browser did not return probe output')
  r=json.loads(html.unescape(mt[1]))
  if 'error' in r:raise RuntimeError(r['error'])
  for n,encoded in r.pop('frames').items():
   data=base64.b64decode(encoded,validate=True);assert data.startswith(b'\x89PNG')
   (d/(n+'.png')).write_bytes(data)
  r.update(sourceSha256=hashlib.sha256(src.read_bytes()).hexdigest(),bytes=src.stat().st_size,views=views,wall=elapsed,virtual='--virtual-time-budget=60000' in args)
  print(json.dumps(r),file=out,flush=True)
  if perf:(p/'bench.json').write_text(json.dumps(r,indent=1),'utf8')
  print([v['id']for v in views],r['renderer'],r['setup'],r['elapsed'],elapsed,flush=True)
if perf:batch(shots[:1])
else:
 for i in range(0,len(shots),16):batch(shots[i:i+16])

