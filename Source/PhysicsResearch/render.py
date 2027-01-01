"""Native V49 WebGL viewer and comparison boards for the local sleeve experiment."""
import sys, importlib.util, subprocess, os, threading, tempfile, time, hashlib, argparse, json, base64, html
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
HERE=Path(__file__).resolve().parent
V49=HERE.parent/'V49'
RELIEF = os.environ.get('E2_VARIANT','')=='relief'
OUT = HERE/'relief' if RELIEF else HERE
DATA = HERE/'relief' if RELIEF else HERE/'results'

spec=importlib.util.spec_from_file_location("r49",V49/"Runtime"/"serve.py")
r49=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r49)
CLIPS=['legacy','soft','happy','overhead','guide']
EDGE=Path(os.environ.get('EDGE_EXE',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'))
def h(b):
    return hashlib.sha256(b).hexdigest()
def packets(test=None):
    answer={}
    counts=json.loads((V49/'Model/Web/static-full.json').read_bytes())['objs']
    for clip in CLIPS if not test else [test[0]]:
        if test: # E0 framing check only, no solver results consumed
            answer[clip]=([test[1]],b'',None)
            continue
        path=DATA/(clip+'.npz')
        if path.exists():
            with np.load(path,allow_pickle=False) as data:
                ids=[int(i) for i in data['frames'].ravel()]
                if len(set(ids))!=len(ids): raise ValueError("Non-unique frame number")
                parts=[]
                for i in [1,2]:
                    for k in (938,939):
                        a=data[f'E{i}_{k}']
                        assert a.shape==(len(ids),counts[f'Game_{k:04}'][1],3) and a.dtype==np.dtype('<i2')
                        parts.append(a)
                bundle=np.ascontiguousarray(np.concatenate(parts,axis=1)).tobytes()
            answer[clip]=(ids,bundle,h(path.read_bytes()))
    if not answer: raise ValueError("No completed results/*.npz")
    return answer
class Handler(r49.LocalHandler):
    def emit(self,content,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(content)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.end_headers()
        try: self.wfile.write(content)
        except (ConnectionResetError,BrokenPipeError): pass
    def do_GET(self):
        if self.headers.get('Host','').lower()!=f'127.0.0.1:{self.server.server_port}':
            self.send_error(403)
            return
        path=urlsplit(self.path).path
        if path=='/capture':
            page="""<!DOCTYPE html><meta charset="utf-8"><body><script>
            const start=performance.now(); window.finished=false;
            const keep=window.keep=()=>{const s=document.createElement('script'); s.src='/wait'; s.onload=()=>s.remove(); document.head.append(s)};
            keep()
            const finish=x=>{window.finished=true;document.body.textContent='BOARD_DATA'+JSON.stringify(x)+'BOARD_END'};
            const fail=e=>finish({error:e?.stack||String(e)});
            window.onerror=(m,u,l,c,e)=>fail(e||m)
            import('/render.js').then(mod=>(REQUEST).check?mod.checkUI():mod.capture(REQUEST)).then(finish).catch(fail);
            </script></body>""".replace('REQUEST',json.dumps(self.server.config))
            return self.emit(page.encode(),'text/html; charset=utf-8')
        if path=='/wait':
            time.sleep(.09)
            return self.emit(b'if(!window.finished&&performance.now()-start<40000)keep()','text/javascript')
        if RELIEF and path in ('/render.js','/'):
            j=HERE/('render.js' if path=='/render.js' else 'render.html')
            data=j.read_text('utf8').replace('联合约束','接触保护 R').replace('局部实验    ·','E2-R    ·').replace('PHYSICS RESEARCH     /','PHYSICS RESEARCH    E2-R    /')
            return self.emit(data.encode('utf8'),'text/javascript' if path=='/render.js' else 'text/html; charset=utf-8')
        if path=='/menu':
            return self.emit(json.dumps({k:v[0] for k,v in self.server.packets.items()}).encode(),'application/json')
        if path.startswith('/packet/') and path[8:] in self.server.packets:
            return self.emit(self.server.packets[path[8:]][1],'application/octet-stream')
        return super().do_GET()
def capture(server,clip,frame,preview,check=False):
    if clip not in server.packets or frame not in server.packets[clip][0]: raise ValueError(f'{clip} {frame} unavailable')
    server.config={'id':clip,'frame':frame,'preview':preview,'check':check}
    url=f'http://127.0.0.1:{server.server_port}/capture'
    # The isolated, ephemeral Edge profile lives next to this script. It is never shared.
    if not EDGE.is_file(): raise RuntimeError("Please set EDGE_EXE")
    with tempfile.TemporaryDirectory(prefix='render-profile-',dir=HERE,ignore_cleanup_errors=True) as scratch:
        assert Path(scratch).resolve().parent==HERE
        profile=Path(scratch)
        subprocess.run(['pwsh','-NoProfile','-File',str(V49/'Validation/Runtime/edge.ps1'),url,scratch,str(EDGE)],cwd=HERE,timeout=345)
        time.sleep(.65)
        body=(profile/'stdout.log').read_text(encoding='utf-8-sig',errors='replace')
        if '>BOARD_DATA' not in body:
            raise RuntimeError((profile/'stderr.log').read_text(encoding='utf-8',errors='replace')[-700:]+body[-550:])
        ans=json.loads(html.unescape(body.split('>BOARD_DATA',1)[1].split('BOARD_END',1)[0]))
        if 'error' in ans:raise RuntimeError(ans['error'])
    if check:
        print(json.dumps(ans,ensure_ascii=False))
        (OUT/'render-check.json').write_text(json.dumps(ans,ensure_ascii=False,indent=2),encoding='utf-8')
        return
    if not preview:
        import reader
        positions=ans.pop('positions')
        src=reader.read(clip,[frame],keys=(938,939,943))
        ix=server.packets[clip][0].index(frame)
        ans['vertex_check']=[]
        with np.load(DATA/(clip+'.npz'),allow_pickle=False) as data:
            for level,cloud in enumerate(positions):
                p={k:np.array(q).reshape(-1,3) for k,q in zip((938,939,943),cloud)}
                maxerr=0.
                for k in p:
                    ref=src[k][0]
                    if level and k!=943:ref=ref+data[f'E{level}_{k}'][ix]*.00001
                    maxerr=max(maxerr,float(np.max(np.linalg.norm(p[k]-ref,axis=-1)))*1000)
                row={'level':level,'max_position_error_mm':maxerr}
                for k in (938,939):
                    s,t=reader.seam(k)
                    row[str(k)+'_gap_mm']=float(np.max(np.linalg.norm(p[k][s]-p[943][t],axis=-1)))*1000
                ans['vertex_check'].append(row)
                if not maxerr<.01:raise ValueError(row)
    jpeg=base64.b64decode(ans.pop('jpg'))
    assert jpeg[:2]==b'\xff\xd8' and jpeg[-2:]==b'\xff\xd9' and len(jpeg)<1500*1024
    name=('guard-' if RELIEF else '')+f'render-{clip}-F{frame:03}' + ('-preview' if preview else '')
    out=OUT/(name+'.jpg')
    if out.exists() and not preview:
        if out.read_bytes()!=jpeg:raise FileExistsError("Keep first evidence; move your earlier render to a separate folder before re-capturing: "+name)
    else:out.write_bytes(jpeg)
    ans.update(sha256=h(jpeg),source=server.packets[clip][2],size=len(jpeg))
    (OUT/(name+'.json')).write_text(json.dumps(ans,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out.name,len(jpeg),ans.get('device'),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--capture',nargs=2,metavar=('CLIP','FRAME'))
    ap.add_argument('--preview',action='store_true',help='E0 camera test only')
    ap.add_argument('--check',action='store_true',help='Check the actual viewer and switching controls in local Edge')
    ap.add_argument('--port',type=int,default=0)
    args=ap.parse_args()
    if args.preview and not args.capture:ap.error('use --preview with --capture CLIP FRAME')
    if args.check and args.capture:ap.error('run --check separately')
    if args.capture:
        clip,frame=args.capture
        assert clip in CLIPS
        frame=int(frame)
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        server.packets=packets((clip,frame) if args.preview else None)
        server.config={}
        server.files=r49.resolve_files()
        server.files.update({'/':HERE/'render.html','/render.js':HERE/'render.js'})
        if args.capture or args.check:
            if args.check:
                clip=next(iter(server.packets))
                frame=server.packets[clip][0][0]
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try: capture(server,clip,frame,args.preview,args.check)
            finally: server.shutdown()
        else:
            print(f'http://127.0.0.1:{server.server_port}/',flush=True)
            try: server.serve_forever()
            except KeyboardInterrupt: pass
