"""Render the measured peak of each take in the shipping WebGL application."""
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import sys,json,threading,subprocess,base64,re,html,secrets,mimetypes
from urllib.parse import urlsplit,unquote
from summary import *
dev='--dev' in sys.argv
target='dev' if dev else 'holdout'
q=P/'Scratch' if dev else P
summary=json.loads((q/'summary.json').read_bytes())
shots=[]
for id,c in summary['clips'].items():
    if c['split']!=target:continue
    m=c['auto']['metrics']['major']
    w=m['worst'];f=w['frame'];g=NAMES.index(w['group']);j=w['yaw']//45
    rec=np.load(P/'auto'/target/(id+'.npz'))['views'][f,g,j]
    center=rec[1:]/max(1e-10,rec[0])/1000
    if rec[0]<=0:continue
    shots.append(dict(id=id,label=c['label'],region=CH[g],point=center.tolist(),angle=w['yaw'],pitch=w['pitch'],frame=f,score=round(float(rec[0]),2)))
token=secrets.token_hex(16)
page="""<!doctype html><meta charset=utf-8><body><script>
let finished=false,start=performance.now()
function tick(){const e=document.createElement('script');e.src='/next.js';e.onload=()=>e.remove();document.head.appendChild(e)}
tick()
window.onerror=(msg,u,l,c,e)=>{document.body.textContent=msg+e?.stack;finished=true}
</script><script type=module>
const [shots,token]="""+json.dumps([shots,token],ensure_ascii=False)+';\n'+(P/'peaks.js').read_text('utf8')+'</script>'
class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def do_GET(self):
        path=unquote(urlsplit(self.path).path)
        if path=='/':b=page.encode();mime='text/html; charset=utf-8'
        elif path=='/next.js':b=b'if(!finished&&performance.now()-start<75000)tick()';mime='text/javascript'
        elif re.fullmatch('/Site/[-a-zA-Z0-9_./]+',path) and '..' not in path:
            f=P.parent/path[1:]
            if not f.is_file():return self.send_error(404)
            b=f.read_bytes();mime='text/javascript' if path.endswith('.js') else mimetypes.guess_type(path)[0] or 'application/octet-stream'
        else:return self.send_error(404)
        self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_POST(self):
        n=int(self.headers['Content-Length'])
        if self.path!='/'+token or not 0<n<15000000:return self.send_error(400)
        b=self.rfile.read(n)
        assert b.startswith(b'\x89PNG')
        (q/'Peaks.png').write_bytes(b)
        self.send_response(204);self.end_headers()
    def log_message(self,*args):pass
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as srv:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    url='http://127.0.0.1:%s/'%srv.server_port
    subprocess.run(['pwsh','-NoProfile','-File',str(P/'edge.ps1'),'-page',url,'-job','VisiblePeaks','-maxSeconds','90'],check=True)
    srv.shutdown()
text=(P/'Scratch'/'VisiblePeaks.out').read_text('utf8',errors='ignore')
if 'ENDRESULT</body>' not in text:print(text[-1400:]);raise SystemExit(2)
res=json.loads(html.unescape(text.split('RESULT',1)[1].split('ENDRESULT')[0]))
assert len(res['shots'])==len(shots) and (q/'Peaks.png').is_file()
(q/'peaks.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),'utf8')
print('Peaks',len(shots),res['device'])

