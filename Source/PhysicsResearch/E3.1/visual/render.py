"""Native V49 WebGL viewer and comparison boards for the E3.1 continuous take experiment."""
import sys, importlib.util, subprocess, os, threading, tempfile, time, hashlib, argparse, json, base64, html
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
HERE=Path(__file__).resolve().parent
V49=HERE.parents[2]/'V49'
OUT=HERE
DATA=HERE.parent/'pack'
os.environ['NUMBA_CACHE_DIR']=str(HERE/'cache')
spec=importlib.util.spec_from_file_location("r49",V49/"Runtime"/"serve.py")
r49=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r49)
CLIPS={'seat':125,'rise':181}
EDGE=Path(os.environ.get('EDGE_EXE',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'))
def h(b):
    return hashlib.sha256(b).hexdigest()
def file(clip,label):
    return DATA/(clip+'_'+('C' if label=='A' else label)+'.npz')
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect(clip):
    labels=['A','C']+(['C1'] if file(clip,'C1').is_file() else [])
    raw=np.fromfile(V49/f'Motion/Clips/{clip}.bin','<f4').reshape(-1,156,7)
    assert len(raw)==CLIPS[clip]
    entries={}
    for label in labels:
        path=file(clip,label)
        with np.load(path,allow_pickle=False) as f:
            frames=f['frames'].astype(int).ravel()
            assert np.array_equal(frames,np.arange(1,len(raw)+1))
            assert np.array_equal(raw,f['anim_orig'])
            prefix='A' if label=='A' else 'B'
            counts=[f[prefix+k].size for k in ['_idx','_body_idx','_shorts_idx']]
            entries[label]=dict(length=raw.nbytes+sum(counts)*(4+len(raw)*6),counts=counts,source=sha(path))
    return dict(frames=frames.tolist(),entries=entries)
def packet(clip,label,meta):
    path=file(clip,label)
    assert sha(path)==meta['source']
    level='A' if label=='A' else 'B'
    with np.load(path,allow_pickle=False) as f:
        a=np.asarray(f['anim_orig' if level=='A' else 'anim'],dtype='<f4')
        assert a.shape==(CLIPS[clip],156,7) and np.isfinite(a).all()
        yield a.tobytes()
        for (suffix,dx),n in zip([('_idx','_dx'),('_body_idx','_body'),('_shorts_idx','_shorts')],meta['counts']):
            idx=np.asarray(f[level+suffix],dtype='<u4').reshape(-1)
            assert len(np.unique(idx))==len(idx)==n
            x=f[level+dx]
            assert x.dtype==np.dtype('<i2') and x.size==len(a)*n*3,(clip,level,dx,x.shape,x.dtype)
            yield idx.tobytes()
            yield x.tobytes()
def verify_cloud(ans,clip,frame):
    # Reconstruct one vertex out of 23 in each surface using the offline skinning equations.
    import sys
    sys.path.insert(0,str(V49/'Physics'))
    from engine import skin as gl
    assert Path(gl.__file__).resolve()==V49/'Physics/engine/skin.py'
    ref={k:dict(np.load(V49/f'Physics/Anatomy/{k}.npz')) for k in ('body','shorts')}
    maxerr={}
    for label,obs in zip(ans['compared'],ans.pop('positions')):
        stage='A' if label=='A' else 'B'
        with np.load(file(clip,label),allow_pickle=False) as f:
            ix=f['frames'].tolist().index(frame)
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
                maxerr[label+'_'+key]=float(err.max())
                if err.max()>=.01:raise ValueError((label,key,err.max(),q[err.argmax()]))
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
    return {'frozen':out,'manifest':h(f.read_bytes()),'visual':{k:h((HERE/k).read_bytes()) for k in ('render.html','render.js','render.py','player.js')}}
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
            import('/render.js').then(mod=>(REQUEST).check?mod.checkUI(REQUEST):mod.capture(REQUEST)).then(finish).catch(fail);
            </script></body>""".replace('REQUEST',json.dumps(self.server.config))
            return self.emit(page.encode(),'text/html; charset=utf-8')
        if path=='/wait':
            time.sleep(.09)
            return self.emit(b'if(!window.finished&&performance.now()-start<150000)keep()','text/javascript')
        if path=='/menu':
            return self.emit(json.dumps(self.server.menu).encode(),'application/json')
        if path.startswith('/packet/'):
            parts=path.split('/')
            if len(parts)!=4 or parts[2] not in self.server.menu or parts[3] not in self.server.menu[parts[2]]['entries']:
                return self.send_error(404)
            _,_,clip,label=parts
            meta=self.server.menu[clip]['entries'][label]
            self.send_response(200)
            self.send_header('Content-Type','application/octet-stream')
            self.send_header('Content-Length',str(meta['length']))
            self.send_header('Cache-Control','no-store')
            self.send_header('Cross-Origin-Resource-Policy','same-origin')
            self.end_headers()
            try:
                for b in packet(clip,label,meta):self.wfile.write(b)
            except (ConnectionResetError,BrokenPipeError):pass
            return
        asset=self.server.files.get(path)
        if asset is not None and asset.is_relative_to(V49):
            self.server.readonly.add(asset)
        return super().do_GET()
def capture(server,clip,frame,tag,check=False):
    if clip not in server.menu or frame not in server.menu[clip]['frames']:raise ValueError(f'{clip} {frame} unavailable')
    server.readonly=set()
    server.config={'id':clip,'frame':frame,'check':check}
    labels=list(server.menu[clip]['entries'])
    name=('play-'+clip if check else 'E31-'+clip+f'-F{frame:03}-A-'+labels[-1]) + ('-'+tag if tag else '')
    if (OUT/(name+'.json')).exists() or (OUT/(name+'.jpg')).exists():
        raise FileExistsError('Preserve earlier results. Select a unique --tag.')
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
    ans['references']=references(server)
    ans['source']={label:meta['source'] for label,meta in server.menu[clip]['entries'].items()}
    for label,expected in ans['source'].items():assert sha(file(clip,label))==expected
    if check:
        print(name,json.dumps(ans['summary'],ensure_ascii=False),flush=True)
    else:
        verify_cloud(ans,clip,frame)
        jpeg=base64.b64decode(ans.pop('jpg'))
        assert jpeg[:2]==b'\xff\xd8' and jpeg[-2:]==b'\xff\xd9' and len(jpeg)<1400*1024
        out=OUT/(name+'.jpg')
        with out.open('xb') as f:f.write(jpeg)
        ans.update(sha256=h(jpeg),size=len(jpeg))
        print(out.name,len(jpeg),ans.get('device'),ans['max_position_error_mm'],flush=True)
    with (OUT/(name+'.json')).open('x',encoding='utf-8') as f:
        json.dump(ans,f,ensure_ascii=False,indent=1,allow_nan=False)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    ap=argparse.ArgumentParser(description=__doc__)
    act=ap.add_mutually_exclusive_group()
    act.add_argument('--capture',nargs=2,metavar=('CLIP','FRAME'))
    act.add_argument('--play',choices=CLIPS,help='Run the actual player in local Edge and measure all available levels')
    ap.add_argument('--tag',default='',help='Optional label to keep prior evidence')
    ap.add_argument('--port',type=int,default=0)
    args=ap.parse_args()
    if args.tag and not args.tag.replace('-','').isalnum():ap.error('invalid tag')
    if args.capture:
        clip,frame=args.capture
        assert clip in CLIPS
        frame=int(frame)
    elif args.play:clip,frame=args.play,1
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        clips=[clip] if args.capture or args.play else CLIPS
        server.menu={k:inspect(k) for k in clips if file(k,'C').is_file()}
        if not server.menu:raise ValueError('missing full takes')
        server.config={};server.readonly=set()
        server.files=r49.resolve_files()
        server.files.update({'/':HERE/'render.html','/render.js':HERE/'render.js','/player.js':HERE/'player.js'})
        if args.capture or args.play:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try:capture(server,clip,frame,args.tag,bool(args.play))
            finally:server.shutdown()
        else:
            print(f'http://127.0.0.1:{server.server_port}/',flush=True)
            try:server.serve_forever()
            except KeyboardInterrupt:pass

