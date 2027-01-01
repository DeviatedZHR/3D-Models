"""Native V49 WebGL viewer and comparison boards for the E3 hand/leg comparison."""
import sys, importlib.util, subprocess, os, threading, tempfile, time, hashlib, argparse, json, base64, html
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
HERE=Path(__file__).resolve().parent
V49=HERE.parents[2]/'V49'
OUT=HERE
DATA=HERE.parent/'dataC'
os.environ['NUMBA_CACHE_DIR']=str(HERE/'cache')
spec=importlib.util.spec_from_file_location("r49",V49/"Runtime"/"serve.py")
r49=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r49)
CLIPS=['rise','seat','wrist']
EDGE=Path(os.environ.get('EDGE_EXE',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'))
def h(b):
    return hashlib.sha256(b).hexdigest()
def packets(test=None):
    ans={}
    for clip in (CLIPS if not test else [test[0]]):
        if test:
            ans[clip]=([test[1]],b'',None,[])
            continue
        path=DATA/(clip+'.npz')
        if not path.exists():continue
        parts=[];counts=[]
        with np.load(path,allow_pickle=False) as f:
            frames=f['frames'].astype(int).ravel()
            ids=frames.tolist()
            assert len(ids)==len(set(ids)) and min(ids)>0
            raw=np.fromfile(V49/f'Motion/Clips/{clip}.bin','<f4').reshape(-1,156,7)
            for level,anim in [('A','anim_orig'),('B','anim')]:
                a=np.asarray(f[anim],dtype='<f4')
                assert a.shape==(len(ids),156,7) and np.isfinite(a).all()
                assert level=='B' or np.allclose(a,raw[frames-1],rtol=0.,atol=1e-6)
                parts.append(a.tobytes())
                for suffix,dx in [('_idx','_dx'),('_body_idx','_body'),('_shorts_idx','_shorts')]:
                    idx=np.asarray(f[level+suffix],dtype='<u4').reshape(-1)
                    assert len(np.unique(idx))==len(idx)
                    x=f[level+dx]
                    assert x.dtype==np.dtype('<i2') and x.size==len(ids)*idx.size*3,(clip,level,dx,x.shape,x.dtype)
                    counts.append(len(idx))
                    parts.extend((idx.tobytes(),x.tobytes()))
            ans[clip]=(ids,b''.join(parts),h(path.read_bytes()),counts)
    if not ans:raise ValueError('E3/dataC/*.npz unavailable')
    return ans
def verify_cloud(ans,clip,frame):
    # Reconstruct one vertex out of 23 in each surface using the offline skinning equations.
    import sys
    sys.path.insert(0,str(V49/'Physics'))
    from engine import skin as gl
    assert Path(gl.__file__).resolve()==V49/'Physics/engine/skin.py'
    ref={k:dict(np.load(V49/f'Physics/Anatomy/{k}.npz')) for k in ('body','shorts')}
    with np.load(DATA/(clip+'.npz'),allow_pickle=False) as f:
        ix=f['frames'].tolist().index(frame)
        maxerr={}
        for stage,obs in zip('AB',ans.pop('positions')):
            R,T=gl.matrices(f['anim_orig' if stage=='A' else 'anim'][ix:ix+1])
            for key in ('cloth','body','shorts'):
                if key=='cloth':
                    x,d,w=gl.xyz,gl.ids,gl.w
                    idx,vals=f[stage+'_idx'],f[stage+'_dx']
                else:
                    src=ref[key];x,d,w=src['pos'],src['ids'],src['weights']
                    idx,vals=f[stage+'_'+key+'_idx'],f[stage+'_'+key]
                q=np.arange(0,len(x),23)
                b=d[q];xp=x[q,None,:]-gl.bind[b]
                pred=(w[q,:,None]*(np.einsum('ijab,ijb->ija',R[0,b],xp)+T[0,b])).sum(1)
                off=np.zeros((len(x),3));off[idx.reshape(-1)]=vals[ix].reshape(-1,3)*.00001
                err=np.linalg.norm(pred+off[q]-np.reshape(obs[key],(-1,3)),axis=1)*1e3
                maxerr[stage+'_'+key]=float(err.max())
                if err.max()>=.01:raise ValueError((stage,key,err.max(),q[err.argmax()]))
        ans['vertex_sample_step']=23
        ans['max_position_error_mm']=maxerr
def references(server):
    # Check the actual routes hit by the renderer against the frozen V49 inventory.
    f=V49/'Baseline.sha256'
    assert h(f.read_bytes())==json.loads((V49.parent/'工程管理/interfaces.json').read_bytes())['base_manifest']
    ref={s[66:]:s[:64] for s in f.read_text('utf-8-sig').splitlines() if s}
    import gzip
    reference=json.loads(gzip.decompress((V49.parent/'工程管理/frozen.json.gz').read_bytes()))['files']
    edge='Validation/Runtime/edge.ps1'
    ref[edge]=reference['V49/'+edge][0]
    files={V49/'Runtime/serve.py',V49/'Runtime/routes.json',V49/'Validation/Runtime/edge.ps1'}
    files.update(server.readonly)
    out={}
    for path in sorted(files):
        name=path.relative_to(V49).as_posix()
        value=h(path.read_bytes())
        assert ref[name]==value,name
        out[name]=value
        assert not name.startswith(('Cache/SolverOutput/','Motion/Clips/')) and '-body.gz' not in name
    return {'frozen':out,'manifest':h(f.read_bytes()),'visual':{k:h((HERE/k).read_bytes()) for k in ('render.html','render.js','render.py')}}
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
            return self.emit(b'if(!window.finished&&performance.now()-start<90000)keep()','text/javascript')
        if path=='/counts':
            return self.emit(json.dumps({k:v[3] for k,v in self.server.packets.items()}).encode(),'application/json')
        if path=='/menu':
            return self.emit(json.dumps({k:v[0] for k,v in self.server.packets.items()}).encode(),'application/json')
        if path.startswith('/packet/') and path[8:] in self.server.packets:
            return self.emit(self.server.packets[path[8:]][1],'application/octet-stream')
        asset=self.server.files.get(path)
        if asset is not None and asset.is_relative_to(V49):
            self.server.readonly.add(asset)
        return super().do_GET()
def capture(server,clip,frame,preview,check=False):
    if clip not in server.packets or frame not in server.packets[clip][0]: raise ValueError(f'{clip} {frame} unavailable')
    server.readonly=set()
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
        ans['references']=references(server)
        (OUT/'render-check.json').write_text(json.dumps(ans,ensure_ascii=False,indent=2),encoding='utf-8')
        return
    if not preview:
        verify_cloud(ans,clip,frame)
        ans['references']=references(server)
    jpeg=base64.b64decode(ans.pop('jpg'))
    assert jpeg[:2]==b'\xff\xd8' and jpeg[-2:]==b'\xff\xd9' and len(jpeg)<1400*1024
    name=f'E3C-{clip}-F{frame:03}' + ('-preview' if preview else '')
    if preview:
        (OUT/'framing').mkdir(exist_ok=True)
        name='framing/'+name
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
    ap.add_argument('--preview',action='store_true',help='Framing test on frozen runtime only')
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
        server.config={};server.readonly=set()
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


