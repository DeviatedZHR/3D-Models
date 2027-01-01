"""Browser test harness for the local project. Frames originate in the WebGL canvas."""
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import sys,json,threading,subprocess,base64,re,html,secrets,mimetypes
from urllib.parse import urlsplit,unquote
p=Path(__file__).resolve().parent;root=p.parent
job=sys.argv[1];assert job in ['Quick','Pair','Raw','Multi','Cross','Poses','Check','Web']
clips=json.loads((root/('Check/clips.json' if job in ('Cross','Check') else 'Motion/clips.json')).read_bytes())
if len(sys.argv)>2:clips=[x for x in clips if x['id'] in sys.argv[2:]]
name=job+('_'+'_'.join(x['id'] for x in clips) if len(sys.argv)>2 else '')
d=root/'Scratch'/name;d.mkdir(exist_ok=True,parents=True)
token=secrets.token_hex(12);sent=[]
page="""<!doctype html><meta charset="utf-8"><body><script>
let seed=8823;Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
let tick0=performance.now(),finished=false
function keep(){const a=document.createElement('script');a.src='/again.js';a.onload=()=>a.remove();document.head.append(a)}keep()
window.onerror=(msg,u,l,c,e)=>{document.body.textContent=msg+e?.stack;finished=true}
</script><script type=module>
const [job,clips,token]="""+json.dumps([job,clips,token],ensure_ascii=False)+';\n'+(p/'film.js').read_text('utf8')+'</script>'
class Handler(BaseHTTPRequestHandler):
 protocol_version='HTTP/1.1'
 def do_GET(self):
  path=unquote(urlsplit(self.path).path)
  if path=='/':data=page.encode();mime='text/html; charset=utf-8'
  elif path=='/again.js':data=b'if(!finished&&performance.now()-tick0<540000)keep();';mime='text/javascript'
  elif re.fullmatch('/(Site|Motion|Check)/[-a-zA-Z0-9_./]+',path) and '..' not in path:
   f=root/path[1:]
   if not f.is_file():return self.send_error(404)
   data=f.read_bytes();mime='text/javascript' if path.endswith('.js') else mimetypes.guess_type(path)[0] or 'application/octet-stream'
  else:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def do_POST(self):
  n=int(self.headers['Content-Length'])
  if self.path!='/'+token or not 0<n<24000000:return self.send_error(400)
  for rec,b in json.loads(self.rfile.read(n)):
   data=base64.b64decode(b)
   if job=='Web':
    assert data[1:4]==b'PNG'
    (root/'Review'/'Cycles'/('web-%03d.png'%(rec[1]+1))).write_bytes(data);sent.append(rec);continue
   assert data.startswith(b'\xff\xd8')
   (d/('frame%04d.jpg'%len(sent))).write_bytes(data);sent.append(rec)
  self.send_response(204);self.end_headers()
 def log_message(self,*args):pass
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as srv:
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 url='http://127.0.0.1:%s/'%srv.server_port
 subprocess.run(['pwsh','-NoProfile','-File',str(p/'edge.ps1'),'-page',url,'-job',name,'-maxSeconds','550'],check=True);srv.shutdown()
text=(p/'Scratch'/(name+'.out')).read_text('utf8',errors='ignore')
if 'ENDRESULT</body>' not in text:print(text[-1400:]);raise SystemExit(2)
res=json.loads(html.unescape(text.split('RESULT',1)[1].split('ENDRESULT')[0]));assert len(sent)==res['count']>0
res['frames']=sent;(root/'Review'/(name+'.json')).write_text(json.dumps(res,ensure_ascii=False),'utf8')
print(name,len(sent),res['device'])


