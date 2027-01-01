"""Browser test harness for the local project. Frames originate in the WebGL canvas."""
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import sys,json,threading,subprocess,base64,re,html,secrets,mimetypes
from urllib.parse import urlsplit,unquote
p=Path(__file__).resolve().parent;root=p.parent
name=job=sys.argv[1]
reference=job in ['Reference47','History47']
if reference and '--source' in sys.argv:root=Path(sys.argv[sys.argv.index('--source')+1]).resolve()
records={c['id']:c for f in (('lab','cross','moves')if reference else ('lab','cross','moves','trial'))for c in json.loads((root/'Site/assets'/f/'clips.json').read_bytes())}
new=[t for t,v in records.items()if v.get('split')=='blind']
if job=='Reference47':tags=list(records)
elif job=='History47':tags=[]
elif job=='Temp48':tags=['soft','seat']
elif job in ['Audit48','Review48']:tags=list(records)
elif job in ['Smoke48','Demo48','Quick48','Seat48','Stable48','Low48','Wrist48','Raw48']:tags=['seat']
elif job in ['Legacy48','Socks48']:tags=[]
elif job=='Still48':tags=['both','seat','soft','rise','overhead','guide']+new
elif job=='Proof48':tags=new
elif job=='Extra48':tags=['soft','overhead','rise','guide']
else:raise ValueError(job)
clips=[records[t]for t in tags]
assert clips or job in ('Legacy48','Socks48','History47')
d=p/'Scratch'/name;d.mkdir(exist_ok=True,parents=True)
if job in ('Still48','Socks48'):d=p/'Previews';d.mkdir(exist_ok=True)
if job=='Stable48':d=p/'Stable';d.mkdir(exist_ok=True)
token=secrets.token_hex(12);sent=[]
page="""<!doctype html><meta charset="utf-8"><body><script>
let seed=8823;Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
let tick0=performance.now(),finished=false
function keep(){const a=document.createElement('script');a.src='/again.js';a.onload=()=>a.remove();document.head.append(a)}keep()
window.onerror=(msg,u,l,c,e)=>{document.body.textContent=msg+e?.stack;finished=true}
</script><script type=module>
const [job,clips,token,replica]="""+json.dumps([job,clips,token,reference and '--source' not in sys.argv],ensure_ascii=False)+';\n'+(p/'film48.js').read_text('utf8')+'</script>'
class Handler(BaseHTTPRequestHandler):
 protocol_version='HTTP/1.1'
 def do_GET(self):
  path=unquote(urlsplit(self.path).path)
  if path=='/':data=page.encode();mime='text/html; charset=utf-8'
  elif path=='/again.js':data=b'if(!finished&&performance.now()-tick0<540000)keep();';mime='text/javascript'
  elif re.fullmatch('/(Site)/[-a-zA-Z0-9_./]+',path) and '..' not in path:
   f=root/path[1:]
   if not f.is_file():return self.send_error(404)
   data=f.read_bytes();mime='text/javascript' if path.endswith('.js') else mimetypes.guess_type(path)[0] or 'application/octet-stream'
  else:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def do_POST(self):
  n=int(self.headers['Content-Length'])
  if self.path!='/'+token or not 0<n<24000000:return self.send_error(400)
  for rec,b in json.loads(self.rfile.read(n)):
   if reference:
    assert not b;sent.append(rec);continue
   data=base64.b64decode(b)
   assert data.startswith(b'\xff\xd8')
   filename='frame%04d.jpg'%len(sent)
   if d.name=='Previews':
    assert re.fullmatch(r'[\w\u4e00-\u9fa5-]+',rec['name']);filename='基石少女-V48-'+rec['name']+'.jpg'
   (d/filename).write_bytes(data);sent.append(rec)
  self.send_response(204);self.end_headers()
 def log_message(self,*args):pass
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as srv:
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 url='http://127.0.0.1:%s/'%srv.server_port
 subprocess.run(['pwsh','-NoProfile','-File',str(p/'edge.ps1'),'-page',url,'-job',name,'-maxSeconds','550'],check=True);srv.shutdown()
text=(p/'Scratch'/(name+'.out')).read_text('utf8',errors='ignore')
if 'ENDRESULT</body>' not in text:print(text[-1400:]);raise SystemExit(2)
res=json.loads(html.unescape(text.split('RESULT',1)[1].split('ENDRESULT')[0]));assert len(sent)==res['count']>0
res['frames']=sent;((d if name in ('Temp48','Smoke48','Demo48','Quick48')else p)/(name+'.json')).write_text(json.dumps(res,ensure_ascii=False),'utf8')
print(name,len(sent),res['device'])


