from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import os, subprocess,threading, sys,json,re
from pathlib import Path
from urllib.parse import unquote,urlsplit
p=Path(__file__).resolve().parent
base=(p/'Scratch/FinalZip/V44/Site')if '--zip' in sys.argv else p.parent/'Site'
os.chdir(p.parent)
files={}
class Local(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(base),**kwargs)
 def do_GET(self):
  f=urlsplit(self.path).path
  if f in ['/index.html','/mascot.html','/gate.js']:
   if f=='/gate.js':data=(p/'gate.js').read_bytes()
   else:
    # Keep the original ES module entry and relative paths, attach the UI assertions after setup.
    html=(base/f[1:]).read_text('utf8')
    hook=(p/'hook.js').read_text('utf8').replace('../Work/gate.js','./gate.js')
    data=html.replace('<head>', '<head><script>let seed=4321;Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)</script>').replace('</body>','<script>'+hook+(p/'ui-check.js').read_text('utf8')+'</script></body>').encode()
   self.send_response(200);self.send_header('Content-Type','text/javascript' if f.endswith('.js') else 'text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
  elif f=='/favicon.ico':self.send_response(204);self.end_headers()
  else:super().do_GET()
 def log_message(self,*args):
  f=urlsplit(self.path).path
  files[f]=getattr(self,'code',0)
 def send_response(self,code,*args):self.code=code;return super().send_response(code,*args)
 def guess_type(self,path):return 'text/javascript' if path.endswith('.js') else super().guess_type(path)
with ThreadingHTTPServer(('127.0.0.1',0),Local) as srv:
 t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
 for page in ['index','mascot']:
  url='http://127.0.0.1:%s/%s.html?probe=1'%(srv.server_port,page)
  job=('ziphttp' if '--zip' in sys.argv else 'http')+page
  subprocess.run(['pwsh','-NoProfile',"-Command",f"& ./Work/edge.ps1 '{url}' '{job}' '--window-size=1180,866 --no-proxy-server'"])
  text=(p/'Scratch'/(job+'.out')).read_text('utf8',errors='ignore')
  print(job,len(files),text[text.find('<body'):][:133],flush=True)
  if not files:break
 srv.shutdown()
(p.parent/('Review/ziphttp.json' if '--zip' in sys.argv else 'Review/http.json')).write_text(json.dumps(files,indent=2))

