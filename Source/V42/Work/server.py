import mimetypes,urllib.parse,json,re,os,sys,time
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
P=Path(__file__).resolve().parent;D=P.parent/'Site';os.chdir(D)
mimetypes.add_type('text/javascript','.js');mimetypes.add_type('text/plain','.glsl')
class Page(SimpleHTTPRequestHandler):
 def end_headers(self):
  self.send_header("Cache-Control","public,max-age=600" if self.path.startswith(('/assets/','/vendor/')) else "no-store")
  self.send_header("Cross-Origin-Opener-Policy","same-origin")
  self.send_header("Cross-Origin-Embedder-Policy","require-corp")
  super().end_headers()
 def log_message(self,*a):pass
 def do_POST(self):
  if self.headers.get('Origin')!='http://127.0.0.1:8642' or not re.fullmatch('/out/[a-zA-Z0-9_-]{1,80}\.(?:json|jpg|png|txt|bin)',self.path):return self.send_error(403)
  n=int(self.headers.get('Content-Length','-1'))
  if not 0<=n<=25000000:return self.send_error(400)
  (P/'Lab'/self.path.split('/')[-1]).write_bytes(self.rfile.read(n))
  self.send_response(204);self.end_headers()
 def do_GET(self):
  if self.path.startswith('/status?'):
   req=urllib.parse.urlsplit(self.path).query
   fn=P/('ctl-'+re.sub('[^a-zA-Z0-9_-]','',req)+'.json')
   v=fn.read_bytes() if fn.exists() else b'{}'
   self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(v);return
  if self.path=='/legacy.html':self.path='/_ref.html'
  super().do_GET()
(P/'Lab').mkdir(exist_ok=True)
ThreadingHTTPServer(('127.0.0.1',8642),Page).serve_forever()
