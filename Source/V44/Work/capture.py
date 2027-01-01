"""Deterministic browser render, real canvas frames only. Bind ephemeral loopback."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import base64,os, subprocess,threading,sys,json,re,mimetypes,html
from pathlib import Path
from urllib.parse import unquote,urlsplit
from secrets import token_hex
p=Path(__file__).resolve().parent
os.chdir(p.parent)
job=sys.argv[1]
assert job in ('Take','Compare','Orbit','Slow','Plate','Test','Visible')
fdir=p/'Scratch'/(job+'44');fdir.mkdir(exist_ok=True)
token=token_hex(16)
plans=json.loads((p/'views44.json').read_bytes())
if job=='Test':plans=[v for v in plans if v['id']in ('eye','hairRear','coat','collar','ribbon','zoom893','zoom894','zoom1057','zoom1058','zoom1062','zoom1065','zoom1192','zoom1344','face1065','side1065','portrait','zoom793')]
sets=sys.argv[2:] or ['B','C','OFF','HD']
size=dict(Compare=673,Slow=159,Orbit=288,Take=360).get(job,0)
page="""<!doctype html><meta charset=utf-8><style>body{margin:0}canvas{width:1104px;height:960px}</style><body><canvas></canvas>
<script>let seed=4321;Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const tick0=performance.now()
window.keep=()=>{const t=document.createElement('script');t.src='/again.js';t.onload=()=>t.remove();document.head.append(t)}
window.onerror=(m,u,l,c,e)=>{document.body.textContent='ERROR '+m+e?.stack;window.finished=1};keep()
</script><script type="module">
import {CharacterRenderer} from '/V44/Site/src/CharacterRenderer.js'
import {loadCharacter} from '/V44/Site/src/CharacterLoader.js'
import {CharacterAPI} from '/V44/Site/src/CharacterAPI.js'
const {sin}=Math,ease=a=>a<0?0:a>1?1:a*a*(3-2*a)
let batch=[];async function capture43(canvas,j){
 batch.push(canvas.toDataURL('image/jpeg',.94).split(',')[1])
 if(batch.length===12||j===window.lastFrame)await sendBatch(j)
}
async function sendBatch(j){
  const r=await fetch('/CAPTURE/'+j,{method:'POST',body:JSON.stringify(batch)})
  if(!r.ok)throw Error('capture '+j)
  batch=[]
}
try{
""".replace('CAPTURE',token)+'const plans='+json.dumps(plans)+',passList='+json.dumps(sets)+';window.lastFrame='+str(size-1)+';\n'+(p/dict(Visible='visible.js',Take='movie.js',Orbit='orbit.js',Compare='compare.js',Slow='slow.js',Plate='plate.js',Test='plate.js')[job]).read_text('utf8')+"""
}catch(err){document.body.textContent='ERROR '+err.stack}
window.finished=1
</script></body>"""
class Local(BaseHTTPRequestHandler):
 protocol_version='HTTP/1.1'
 disable_nagle_algorithm=True
 def do_GET(self):
  f=unquote(urlsplit(self.path).path)
  if f=='/':data=page.encode();mime='text/html; charset=utf-8'
  elif f=='/again.js':data=b'if(!window.finished&&performance.now()-tick0<345000)window.keep()';mime='text/javascript'
  elif re.fullmatch(r'/V4[34]/Site/[-A-Za-z0-9_./]+',f) and '..' not in f:
   q=p.parents[1]/f[1:]
   if not q.is_file():return self.send_error(404)
   data=q.read_bytes();mime='text/javascript' if f.endswith('.js') else mimetypes.guess_type(f)[0] or 'application/octet-stream'
  else:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def log_message(self,*args):pass
 def do_POST(self):
  a=re.fullmatch('/'+token+'/([0-9]{1,3})',self.path);n=int(self.headers.get('Content-Length','0'))
  if not a or n>18000000 or n<3000:return self.send_error(400)
  i=int(a.group(1));data=self.rfile.read(n)
  batch=json.loads(data)
  if job in ['Test','Plate']:
   for mode,key,png in batch:
    assert mode in ['B','C','OFF','HD'] and key in [j['id'] for j in plans]
    dest=p.parent/('Review' if job=='Plate' else 'Work/Scratch')/mode
    dest.mkdir(exist_ok=True)
    (dest/(key+'.png')).write_bytes(base64.b64decode(png))
   batch=[]
  assert len(batch)<=12
  for k,b in enumerate(batch):
   img=base64.b64decode(b)
   assert img.startswith(b'\xff\xd8')
   (fdir/('frame%04d.jpg'%(i-len(batch)+1+k))).write_bytes(img)
  self.send_response(204);self.end_headers()
with ThreadingHTTPServer(('127.0.0.1',0),Local) as srv:
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 url='http://127.0.0.1:%s/'%srv.server_port
 subprocess.run(['pwsh','-NoProfile','-Command',f"& ./Work/edge.ps1 '{url}' {job}44 '--window-size=1280,1030 --no-proxy-server' '0' 370"],check=True)
 srv.shutdown()
text=(p/'Scratch'/(job+'44.out')).read_text('utf8',errors='ignore')
if 'ENDRESULT</body>' not in text:print(text[-600:]);raise SystemExit(2)
res=json.loads(html.unescape(text.split('RESULT',1)[1].split('ENDRESULT')[0]))
if size:assert len(res['frames'])==len(list(fdir.glob('frame*.jpg')))==size
(p.parent/'Review'/(job+'.json')).write_text(json.dumps(res))
print(job,len(res['frames']),set(f[1]for f in res['frames'])if job=='Take' else 'paired')


