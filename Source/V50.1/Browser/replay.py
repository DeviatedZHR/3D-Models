"""Material replay of short V50.1 world-space solve samples on the protected V50 renderer.
No asset or result is written to V50. Independent reference task uses its original packets.
"""
from pathlib import Path
import sys, html, tempfile, json, re, time, subprocess, importlib.util, os, threading, secrets, hashlib
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit
import numpy as np
from cameras import SHOTS,DEFAULT,B,R,camera,pose
sys.dont_write_bytecode=True
S=importlib.util.spec_from_file_location('runtime50',R/'Runtime/serve.py')
v=importlib.util.module_from_spec(S);S.loader.exec_module(v)
P=B.parent/'Frames'
src=['raw','pose','final']
stages=['old'+s for s in src]+src
def digest(path):
 with open(path,'rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
def run(keys,folder='Stills',native=False,plates=False,triplet=False):
 dest=B/folder
 if not re.fullmatch('[A-Za-z0-9_-]+',folder):raise ValueError(folder)
 dest.mkdir(exist_ok=True)
 specs={k:camera(k) for k in keys}
 edges={k:P/(k+'.npz') for k in keys}
 route='/_out/'+secrets.token_hex(16)+'/'
 tasks={k:dict(key=k,pose=pose(k).ravel().tolist(),**specs[k],digest='native' if native else digest(edges[k])) for k in keys}
 sheets={}
 if plates:
  for k in ['guide-007','left-063']:
   sheets[k]=json.loads((dest/(k+'.json')).read_bytes())
  sheets['three']=triplet
 page="""<!doctype html><meta charset=utf-8><body><script>
 const start=performance.now()
 function finish(r){if(!window.done){window.done=1;document.body.textContent='TESTDATA'+JSON.stringify(r)+'TESTEND'}}
 function fail(e){finish({error:String(e?.stack||e)})}
 window.onerror=(m,u,l,c,e)=>fail(e||m)
 window.addEventListener('unhandledrejection',e=>fail(e.reason))
 window.keep=()=>{const s=document.createElement('script');s.src='/__gate';s.onload=()=>s.remove();document.head.append(s)}
 keep()
 </script><script type=module>
 import {run} from '/__film.js'
 run(TASK,ROUTE,NATIVE).then(finish).catch(fail)</script>""".replace('TASK',json.dumps(sheets if plates else list(tasks.values()))).replace('ROUTE',json.dumps(route)).replace('NATIVE',json.dumps(native))
 class Handler(v.LocalHandler):
  protocol_version='HTTP/1.1'
  disable_nagle_algorithm=True
  def do_GET(self):
   path=urlsplit(self.path).path
   if path=='/__gate':
    time.sleep(.12);self.emit(b'if(!window.done&&performance.now()-start<310000)keep()')
   elif path=='/__capture':self.emit(page.encode(),'text/html')
   elif path=='/__film.js':self.emit((B/('board.js' if plates else 'render.js')).read_bytes())
   elif path.startswith('/__sample/'):
    key,stage=path.split('/')[-2:]
    if key not in tasks or stage not in stages or native:return self.send_error(404)
    with np.load(edges[key],allow_pickle=False) as ar:
     buf=b''
     for name in ('','972','973','974','975'):
      a=ar[stage+name].astype('<f4',copy=False)
      if not np.isfinite(a).all():raise ValueError(stage+name)
      buf+=a.tobytes(order='C')
    self.emit(buf,'application/octet-stream')
   else:super().do_GET()
  def emit(self,data,mime='text/javascript'):
   self.send_response(200);self.send_header('Content-Length',str(len(data)))
   self.send_header('Content-Type',mime);self.end_headers();self.wfile.write(data)
  def do_POST(self):
   n=int(self.headers.get('Content-Length',0));f=self.path.removeprefix(route)
   if (self.headers.get('Origin')!=url or not self.path.startswith(route) or not re.fullmatch('[a-zA-Z0-9_-]{1,58}[.](jpg|png)',f) or not 32<n<3000000):return self.send_error(403)
   (dest/f).write_bytes(self.rfile.read(n));self.emit(b'ok')
 edge=Path(os.environ.get('EDGE_EXE',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'))
 with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
  server.files=v.resolve_files()
  if plates:
   for f in dest.glob('*.jpg'):server.files['/img/'+f.name]=f.resolve()
   if triplet:
    images=B.parent/'Blender'/('Test' if folder=='Trial' else 'Render')
    for f in images.glob('*.png'):server.files['/img/'+f.name]=f.resolve()
  url=f'http://127.0.0.1:{server.server_port}'
  threading.Thread(target=server.serve_forever,daemon=True).start()
  try:
   with tempfile.TemporaryDirectory(prefix='edge-',dir=B,ignore_cleanup_errors=True) as temp:
    a=subprocess.run(['pwsh','-NoProfile','-File',str(R/'Review/edge.ps1'),url+'/__capture',temp,str(edge)],timeout=355)
    text=(Path(temp)/'stdout.log').read_text('utf-8-sig',errors='replace')
    if '>TESTDATA' not in text or 'TESTEND</body>' not in text:
     print(text[-600:],(Path(temp)/'stderr.log').read_text('utf-8',errors='replace')[-1300:]);raise ValueError(a.returncode)
    data=json.loads(html.unescape(text.split('>TESTDATA',1)[1].split('TESTEND')[0]))
    if 'error'in data:raise ValueError(data['error'])
    if plates:
     print(data)
     (dest/'boards.json').write_text(json.dumps(data),'utf8')
     return
    if not native: assert all(digest(edges[k])==tasks[k]['digest']for k in keys)
    for k in keys:
     (dest/(k+'.json')).write_text(json.dumps(dict(device=data['device'],camera=specs[k],inputDigest=tasks[k]['digest'],samples=data['samples'][k]),ensure_ascii=False,indent=1),'utf8')
     print(k,[(r['stage'],r['tests'],r['patch'])for r in data['samples'][k]])
  finally:server.shutdown()
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--native',action='store_true');p.add_argument('--board',action='store_true');p.add_argument('--triplet',action='store_true');p.add_argument('--dir');p.add_argument('frames',nargs='*');a=p.parse_args()
 keys=a.frames or (['guide-007','left-063'] if a.native else [k for k in DEFAULT if (P/(k+'.npz')).is_file()])
 if a.board or a.triplet:
  run([],a.dir or 'Stills',plates=True,triplet=a.triplet);sys.exit(0)
 if not keys:raise ValueError('No representative samples')
 run(keys,a.dir or ('Native' if a.native else 'Stills'),a.native)

