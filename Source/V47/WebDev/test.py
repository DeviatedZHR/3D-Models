"""Run the production pages in an isolated headless Edge, via HTTP or the offline bundle."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlparse
import sys,threading,subprocess,os,json,html,base64
here=Path(__file__).resolve().parent;site=Path(os.environ.get('LAB_SITE',str(here.parent/'Site'))).resolve()
scratch=here/'Scratch';scratch.mkdir(exist_ok=True)
def check(kind,offline=False,label=''):
    key=('file' if offline else 'http')+kind+label
    name=kind if kind in ['index','mascot','body'] else 'body' if kind in ['perf','liveperf'] else 'lab'
    main=(site/(name+'.html')).read_text('utf8')
    urls={}
    event='labready' if name in ['lab','body'] else 'keystoneready'
    code=(here/(('lab' if kind in ['cross','moves'] else kind if name in ['lab','body'] else 'ui-check')+'.js')).read_text('utf8')
    hook="""
const tick0=performance.now()
window.keep=()=>{const s=document.createElement('script');s.src='GATE';s.onload=()=>s.remove();document.head.append(s)}
window.fail=err=>{document.body.textContent='ERROR '+err;window.finished=true}
window.onerror=(m,u,l,c,e)=>fail([m,u,l,c,e?.stack].join(' '))
window.addEventListener('unhandledrejection',e=>fail(e.reason?.stack||e.reason))
keep()
window.addEventListener('EVENT',async()=>{
 try{await go(window.lab||window.character,document.querySelector('#buddy'));window.finished=true}
 catch(e){fail(e.stack||e)}
})
""".replace('EVENT',event).replace('GATE',(here/'gate.js').as_uri() if offline else '/gate.js')
    if offline:
        # Preserve fragment links in mascot.html while resolving the static asset root.
        main=main.replace('href="#', 'href="'+(scratch/(key+'.html')).as_uri()+'?probe=1#')
    src=main.replace('<head>','<head>'+('<base href="'+site.as_uri()+'/">' if offline else '')+'<script>let seed=4321;Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)</script>').replace('</body>','<script>'+hook+'\n'+code+'</script></body>')
    class Test(SimpleHTTPRequestHandler):
        def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(site),**kwargs)
        def do_GET(self):
            p=urlparse(self.path).path
            if p=='/'+name+'.html':data=src.encode()
            elif p=='/gate.js':
                import time
                time.sleep(.08);data=(here/'gate.js').read_bytes()
            elif p=='/favicon.ico':self.send_response(204);self.end_headers();return
            else:return super().do_GET()
            self.send_response(200);self.send_header('Content-type',self.guess_type(p));self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
        def guess_type(self,path):return 'text/javascript' if path.endswith('.js') else 'text/html; charset=utf-8' if path.endswith('.html') else super().guess_type(path)
        def log_message(self,*args): pass
        def send_response(self,code,*args):urls[urlparse(self.path).path]=code;super().send_response(code,*args)
    with ThreadingHTTPServer(('127.0.0.1',0),Test) as srv:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        page='http://127.0.0.1:'+str(srv.server_port)+'/'+name+'.html'
        if offline:
            f=scratch/(key+'.html');f.write_text(src,'utf8');page=str(f)
        flags='?manual=1&w=960&h=900&mode=raw' if name in ['lab','body'] else '?probe=1'
        if kind in ['cross','moves']:flags+='&'+kind
        if kind=='body':flags='?manual=1&w=960&h=900'
        if kind in ['perf','legacyperf','liveperf']:flags='?manual=1&w=987&h=697&mode=auto&perf=1&layer=full&plain'
        subprocess.run(['pwsh','-NoProfile','-File','edge.ps1',page+flags,key,'custom','0','260'],check=True,cwd=here)
        srv.shutdown()
    txt=(scratch/(key+'.out')).read_text('utf8',errors='ignore')
    if 'ENDRESULT</body>' not in txt:
        print(txt[-600:]);raise ValueError('No result '+key)
    data=json.loads(html.unescape(txt.split('>RESULT',1)[-1].split('ENDRESULT')[0]))
    data['requests']=urls
    if 'preview' in data:
        for n,encoded in data.pop('preview').items():(scratch/(key+n+'.png')).write_bytes(base64.b64decode(encoded.split(',')[-1]))
    (here/(key+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    print(key,len(data.get('tests',[])),data.get('error'),flush=True)
    if data.get('error'):raise AssertionError(data['error'])
if __name__=='__main__':
    for name in sys.argv[1:] or ['lab','index','mascot','perf']:
        check(name.removeprefix('file'),name.startswith('file'),os.getenv('LAB_TEST_LABEL',''))






