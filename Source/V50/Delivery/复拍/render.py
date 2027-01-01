"""Rebuild mounted browser stills, foreground draw data and film frames.
Only headless loopback requests with explicit project route maps are used.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit
import threading, os, tempfile, html, json, subprocess, sys, re, time, importlib.util, secrets, html as entities
sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
base = here.parent.parent
edge=Path(os.environ.get('EDGE_EXE',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'))
def load(folder):
 s=importlib.util.spec_from_file_location('preview'+folder.name,folder/'Runtime'/'serve.py')
 p=importlib.util.module_from_spec(s);s.loader.exec_module(p)
 return p

def render(job):
 root = base.parent/'V49' if job in ['ref','colors'] else base
 p=load(root)
 stamp=secrets.token_hex(18)
 gate = b"if(!window.finished && performance.now()-begin<310000)keep()"
 route='/_out/'+stamp+'/'
 page="""<!DOCTYPE html><meta charset=utf-8><body><script>
 const begin=performance.now()
 window.keep=()=>{const s=document.createElement('script');s.src='/__gate';s.onload=()=>s.remove();document.head.append(s)}
 keep()
 function finish(r){if(!window.finished){window.finished=true;document.body.textContent='TESTDATA'+JSON.stringify(r)+'TESTEND'}}
 function fail(e){finish({error:String(e?.stack||e)})}
 window.onerror=(m,u,l,c,e)=>fail(e||m)
 window.addEventListener('unhandledrejection',e=>fail(e.reason))
 </script><script type=module>
 import {run} from '/_show.js'
 run(JOB,ROUTE).then(finish).catch(fail)</script>""".replace('JOB',json.dumps(job)).replace('ROUTE',json.dumps(route))
 if job=='ui':
    page=page.split('<script type=module>')[0]+(here/'ui.html').read_text('utf-8')
 if job=='page':
    page=page.split('<script type=module>')[0]+"""<script>
    const frame=document.createElement('iframe')
    frame.onload=async()=>{
      const doc=frame.contentDocument,photos=[...doc.querySelectorAll('article img')]
      for(const img of photos){img.loading='eager';await img.decode()}
      const n=photos.filter(p=>p.naturalWidth>400).length
      
      if(n!==photos.length||n!=8||doc.querySelectorAll('table').length!=5||!doc.querySelector('#test'))throw Error('gallery')
      finish({pass:true,decoded:n,tables:5,title:doc.title})
    }
    frame.src='/__page';document.body.append(frame)
    </script>"""
 class Handler(p.LocalHandler):
   protocol_version='HTTP/1.1'
   def do_GET(self):
    path=urlsplit(self.path).path
    if path=='/__gate':
     time.sleep(.12);self.emit(gate)
    elif path=='/_show.js': self.emit((here/'film.js').read_bytes())
    elif path=='/__peaks': self.emit((here/'exposure.json').read_bytes(),'application/json')
    elif path=='/__page': self.emit((here.parent/'基石少女-V50-验收与复建.html').read_bytes(),'text/html')
    elif path=='/__capture': self.emit(page.encode(),'text/html')
    else:super().do_GET()
   def emit(self,data,mime='text/javascript'):
    self.send_response(200);self.send_header('Content-Length',str(len(data)))
    self.send_header('Content-Type',mime+'; charset=utf-8');self.end_headers();self.wfile.write(data)
   def do_POST(self):
    size=int(self.headers.get('Content-Length',0))
    filename=self.path.removeprefix(route)
    if self.headers.get('Origin')!=url or not self.path.startswith(route) or not re.fullmatch(r'([a-zA-Z0-9_-]{1,50})\.(jpg|png)',filename) or not 32<size<8000000:
      self.send_error(403);return
    dst=here/('Frames' if filename.startswith('movie') else 'Stills')/filename
    dst.parent.mkdir(exist_ok=True)
    dst.write_bytes(self.rfile.read(size));self.emit(b'ok')
    if not filename.startswith('movie') or filename.endswith('00.jpg'):print(filename,flush=True)
 if job=='sample':
    import numpy as np
    src=here/'sample.json'
    data=[]
    for j,rel in enumerate(['Tailor/facing.npz','Lining/lining.npz']):
      mesh=dict(np.load(base/rel))
      data.append(dict(name='Game_097'+str(j+4),**{k:mesh[k].ravel().tolist() for k in ['pos','faces','ids','weights','anchors','body_index','body_weight','fade_index','fade_weight'] if k in mesh}))
    data[0]['seamPairs']=json.loads((base/'Rig/seams50.json').read_bytes())['pairs']
    src.write_text(json.dumps(data),'utf-8')
    routes={'/assets/'+name:(base/value).resolve() for name,value in json.loads((base/'Runtime/routes.json').read_bytes()).items()}
    routes.update({'/'+a.relative_to(base/'Runtime').as_posix():a for d in ['vendor','src']for a in (base/'Runtime'/d).rglob('*') if a.is_file()})
    routes['/assets/garments50.json']=src.resolve()
 else:routes=p.resolve_files()
 if job=='colors':
    for name in ['Material_upper_body.webp','Material_upper_body-hd.webp']:
      routes['/assets/'+name]=(base/'Model/Web'/name).resolve()
    routes['/src/CharacterMaterial.js']=(base/'Runtime/src/CharacterMaterial.js').resolve()
 if job in ['wave','plus','sweep','preview','mask','proof','old','beta','dry','priorA','priorB','peak']:
    ref=load(base.parent/'V49').resolve_files()
    routes.update({'/ref'+a:b for a,b in ref.items()})
 with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
    server.files=routes
    url=f'http://127.0.0.1:{server.server_port}'
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
      with tempfile.TemporaryDirectory(prefix='edge-',dir=here,ignore_cleanup_errors=True) as temp:
        a=subprocess.run(['pwsh','-NoProfile','-File',str(here/'edge.ps1'),url+'/__capture',temp,str(edge)],timeout=355)
        text=(Path(temp)/'stdout.log').read_text('utf-8-sig',errors='replace')
        if '>TESTDATA' not in text or 'TESTEND</body>' not in text:
          print(text[-600:],(Path(temp)/'stderr.log').read_text('utf-8',errors='replace')[-1300:]);raise ValueError(a.returncode)
        data=json.loads(entities.unescape(text.split('>TESTDATA',1)[1].split('TESTEND')[0]))
        if 'error'in data:raise ValueError(data['error'])
        (here/(job+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8')
        print(job, list(data.keys()),flush=True)
    finally:server.shutdown()
if __name__=='__main__':
 for job in sys.argv[1:]:render(job)
