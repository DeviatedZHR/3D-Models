"""Independent V49 window ablation. No full animation bake. Run without flags to inspect gate data only."""
import os,sys,json,csv,time,hashlib,gzip,inspect,argparse,traceback
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];V=ROOT/'V49';E3=P.parents[1]/'E3'
if not __debug__:raise RuntimeError('keep assertions enabled')
sys.dont_write_bytecode=True
os.environ['NUMBA_CACHE_DIR']=str(P/'jit')
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.path.insert(0,str(V/'Physics'))
import numpy as np
from numpy.linalg import norm
from engine import build,seat,surface47
from engine.pose import angle,blur,ease,matrices,bind,xyz,sel
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def refs():
    fs=[*sorted((V/'Physics/engine').glob('*.py')),V/'Physics/props.json',V/'Model/Web/character-static.glb.gz',V/'Model/Web/static-full.json',V/'Physics/Anatomy/body.npz',V/'Physics/Anatomy/shorts.npz']
    fs+=[V/'Baseline.sha256',E3/'check/audit/crop.csv']
    for clip in ['rise','seat']:
        fs.extend([V/'Motion/Clips'/(clip+'.bin'),V/'Cache/Anatomy/Delta'/(clip+'.npz'),*[V/'Cache/SolverOutput'/(clip+'-'+name+'.gz') for name in ('pose','collision')],E3/'data'/(clip+'.npz')])
    hashes={p.relative_to(ROOT).as_posix():sha(p) for p in fs}
    manifest={r[66:]:r[:64] for r in (V/'Baseline.sha256').read_text('utf-8-sig').splitlines() if r}
    for k,v in hashes.items():
        if k.startswith('V49/') and not k.endswith('Baseline.sha256'):assert manifest[k[4:]]==v,k
    assert hashes['V49/Physics/engine/seat.py']=='c79e168a48e03aa05046ba38f167b18021672cf643c3d406c861215b3357123a'
    return hashes
def calculate_features(clip,a):
    # Elevation of the *sampled* shorts surface. In pelvis space projecting on grav cancels the rotation.
    r,b=matrices(a)
    j=(b-b[:,1:2])@r[:,1]+bind[1]
    hip=[];knee=[]
    for h in (101,109):
        d=j[:,h+2]-j[:,h]
        hip.append(np.arctan2(-d[:,1],-d[:,2]))
        knee.append(angle(d,j[:,h+4]-j[:,h+2]))
    u=surface47.shorts
    f=surface47.d.pant
    z=np.zeros((len(a),len(u)))
    for c in range(4):
        i=f['ids'][u,c]
        z+=f['weights'][u,c]*(b[:,i,2]+np.einsum('fvj,vj->fv',r[:,i,2,:],f['pos'][u]-bind[i]))
    with np.load(V/'Cache/Anatomy/Delta'/(clip+'.npz')) as dd:
        col=np.full(len(f['pos']),-1)
        col[dd['shorts_idx']]=np.arange(len(dd['shorts_idx']))
        have=col[u]>=0
        z[:,have]+=np.rint(dd['shorts'][:,col[u][have],2].astype(float)*1e5)*1e-5
    return dict(hipL=hip[0],hipR=hip[1],kneeL=knee[0],kneeR=knee[1],height=z.min(1)-.011)
def state(full,start,end):
    m={k:v[start-1:end] for k,v in full.items()}
    hi=m['hipL'];hr=m['hipR']
    high=ease(np.maximum(hi,hr),1.04,1.42)
    sit=ease(np.minimum(hi,hr),.80,1.47)*ease(np.minimum(m['kneeL'],m['kneeR']),.80,1.39)
    ref=np.percentile(m['height'][sit>np.max(sit)*.90],7) if np.max(sit)>.10 else -10.
    plane=np.minimum(ref,m['height'])
    gates=[]
    for k in (946,944,940):
        x,y,z=xyz[sel(k)].T
        mix=ease(x,-.085,.085)
        flex=hi[:,None]*mix+hr[:,None]*(1-mix)
        w=ease(blur(flex,.68),.54,1.31)*ease(z,1.145,1.04)*seat.engaged(m)[:,None]
        gates.append((w*ease(flex,.6,1.12)*ease(z,1.13,1.035)).max(1))
    def first(v):
        ind=np.flatnonzero(v)
        return int(ind[0]+start) if len(ind) else None
    return dict(start=start,end=end,gate_first=[first(v>.00001)for v in gates],high_first=first(high>0),
                high_1e4_first=first(high>.0001),sit_first=first(sit>0),peak_sit=float(sit.max()),
                auto_reference_m=float(ref),plane=plane,sit=sit,gate_max=np.stack(gates).max(0))
def staticdata(clip):
    a=np.fromfile(V/'Motion/Clips'/(clip+'.bin'),'<f4').reshape(-1,156,7)
    m=calculate_features(clip,a)
    full=state(m,1,len(a))
    old=np.load(E3/'data'/(clip+'.npz'))
    states={'full':full}
    for key in ([13] if clip=='rise' else [19,64,117]):
        low=key-7;high=key+7
        short=state(m,low,high)
        states[str(key)]=short
        mask=abs(old['frames']-key)<=4
        assert np.array_equal(old['anim_orig'][mask],a[key-5:key+4])
        assert np.max(abs(short['plane'][3:-3]-old['A_plane'][mask]))<1e-10
        assert np.max(abs(short['sit'][3:-3]-old['A_seat_weight'][mask]))<1e-10
    return a,m,states,old
def public(states):
    return {k:{f:v for f,v in z.items() if not isinstance(v,np.ndarray)}for k,z in states.items()}

def decode(clip,frames):
    # Decode the two frozen streams independently. Frame ids in the headers are zero-based.
    dx=np.zeros((len(frames),len(xyz),3),np.int32)
    for name in ('pose','collision'):
        raw=gzip.decompress((V/'Cache/SolverOutput'/(clip+'-'+name+'.gz')).read_bytes())
        off=4+int.from_bytes(raw[:4],'little')
        _,_,blocks=json.loads(raw[4:off])
        for layer,obj,rows,nv in blocks:
            assert layer==name
            indices=np.frombuffer(raw,'<u4',nv,off);off+=nv*4
            data=np.frombuffer(raw,'<i2',len(rows)*nv*3,off).reshape(len(rows),nv,3)
            off+=len(rows)*nv*9
            lookup={rf:i for i,rf in enumerate(rows)}
            for ji,fr in enumerate(frames):
                if fr-1 in lookup:dx[ji,indices]+=data[lookup[fr-1]]
        assert off==len(raw)
    return dx
ORIGINAL=seat.contact
def instrument(s,restore_gate,restore_ref,restore_high,trace):
    # In-memory copy only. Same call graph, no change to the source or production file.
    src=inspect.getsource(ORIGINAL)
    scope={**vars(seat),'_ref':s['auto_reference_m'],'_enabled':{k:v is not None for k,v in zip((946,944,940),s['gate_first'])},'_high':s['high_first'] is not None,'_high2':s['high_1e4_first'] is not None,'_trace':trace}
    def replace(x,y):
        nonlocal src
        assert src.count(x)==1,x
        src=src.replace(x,y)
    if restore_gate:replace('if not np.any(gate>.00001):','if not _enabled[k]:')
    if restore_ref:replace('seat=np.minimum(ref,height)', 'seat=np.minimum(_ref,height)')
    if restore_high:
        replace('if high.max()>0:', 'if _high:')
        replace('if high.max()>.0001:', 'if _high2:')
    # Measure the posterior gravity drop and aft offset before any later processing.
    replace('  out-=blur(dist,.66)[...,None]*grav[:,None]',"""  if k==946:
   _trace['free']=free[:,891].copy()
   _trace['posterior']=float(posterior[891])
   _trace['before']=out[:,891].copy()
   _trace['drop']=blur(dist,.66)[:,891].copy()
  out-=blur(dist,.66)[...,None]*grav[:,None]""")
    replace('  out+=.009*(posterior*bend)[...,None]*aft[:,None]',"""  out+=.009*(posterior*bend)[...,None]*aft[:,None]
  if k==946:_trace['after']=out[:,891].copy()""")
    exec(compile(src,'<E31 in-process seat ablation>','exec'),scope)
    return scope['contact']
def window(a,full,start,end,frames,choices):
    part=a[start-1:end].copy()
    ns=frames-start
    assert len(part)<=35
    # Reuse local 15-frame skin/body calculations only for identical input, never prior garments.
    surfaces=surface47.surfaces
    cached={}
    def memo(arg,r,b):
        assert np.array_equal(arg,part)
        if not cached:
            cached['data']=surfaces(arg,r,b)
            cached['live']=surface47.live
        surface47.live=cached['live']
        return cached['data']
    try:
        surface47.surfaces=memo
        for label,g,ref,h in choices:
            tr={}
            seat.contact=instrument(full,g,ref,h,tr) if label!='plain' else ORIGINAL
            tick=time.perf_counter()
            raw,p,q,_,m,_=build.calc(part,24)
            elapsed=time.perf_counter()-tick
            if ref:
                assert np.max(abs(m['estimated_seat_plane']-full['plane'][start-1:end]))<1.e-9
            arr=np.zeros((len(frames),len(xyz),3),np.int32)
            for k in p:
                arr[:,sel(k)]=np.rint(p[k][ns]*1e5).astype('i')+np.rint(q[k][ns]*1e5).astype('i')
            if tr:
                world=(tr['after']-tr['before'])@np.eye(3)
                tr['delta']=np.einsum('fab,fb->fa',m['pelvis_R'],world)[ns]*1000
                tr['drop']=tr['drop'][ns]*1000
                tr['free']=tr['free'][ns]
            del p,q,m,raw
            yield label,arr,tr,elapsed
    finally:
        surface47.surfaces=surfaces
        seat.contact=ORIGINAL
def save(out,name,rows):
    with (out/name).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def one(clip,center,a,states,old,out,extra):
    frames=np.arange(center-4,center+5)
    d0=decode(clip,frames)
    approx=np.zeros_like(d0)
    approx[:,old['A_idx']]=old['A_dx'][np.searchsorted(old['frames'],frames)]
    with (E3/'check/audit/crop.csv').open(encoding='utf-8-sig',newline='') as f:
        peak={int(r['frame']):float(r['max_mm'])for r in csv.DictReader(f) if r['clip']==clip}
    ix=sel(946).start+891
    assert ix==92940
    assert max(abs(norm(d0-approx,axis=2).max(1)*.01-[peak[f] for f in frames]))<1e-8
    rows=[]
    def record(label,arr,tr,t,start,end):
        diff=(arr-d0)*.01
        mag=norm(diff,axis=2)
        move=(arr-approx)*.01
        first=len(rows)
        for i,frame in enumerate(frames):
            w=mag[i].argmax()
            row=dict(clip=clip,center=center,start=start,end=end,test=label,frame=int(frame),seconds=t,max_mm=mag[i,w],global_vertex=w,n_gt1=int((mag[i]>1.).sum()),n_nonidentical=int((mag[i]>0.).sum()),rms_mm=np.mean(mag[i]**2)**.5)
            for k in [938,939,940,941,942,944,946,951,952]:
                row['max_'+str(k)]=mag[i,sel(k)].max()
            row.update(witness_mm=mag[i,ix],delta_from_short_mm=norm(move[i,ix]),posterior_mask=tr.get('posterior',''),free=tr['free'][i] if tr else '',drop_mm=tr['drop'][i] if tr else '',
                       posterior_norm_mm=norm(tr['delta'][i]) if tr else '',other_than_posterior_mm=norm(move[i,ix]-tr['delta'][i]) if tr else '')
            for j,axis in enumerate('xyz'):
                row['witness_error_'+axis]=diff[i,ix,j]
                row['posterior_'+axis]=tr['delta'][i,j] if tr else ''
            rows.append(row)
        print(clip,center,label,'max',round(mag.max(),6),'witness F010',round(mag[1,ix],6),'time',round(t,3),flush=True)
    record('E3_crop',approx,{},0,center-7,center+7)
    choices=[]
    if clip=='rise':
        choices=[('plain',False,False,False),('ref_only',False,True,False),('gate_only',True,False,False)]
    choices.append(('global',True,True,True))
    for label,arr,tr,t in window(a,states['full'],center-7,center+7,frames,choices):
        record(label,arr,tr,t,center-7,center+7)
        if label=='plain':assert np.array_equal(arr,approx)
    if extra:
        lo=max(center-16,1);hi=min(center+16,len(a))
        for label,arr,tr,t in window(a,states['full'],lo,hi,frames,[('global_ctx12',True,True,True)]):
            record(label,arr,tr,t,lo,hi)
    save(out,f'{clip}_{center:03d}.csv',rows)
def main():
    par=argparse.ArgumentParser(description=__doc__)
    par.add_argument('--solve',action='store_true')
    par.add_argument('--seat',action='store_true')
    par.add_argument('--longer',action='store_true')
    args=par.parse_args()
    stamp=time.perf_counter()
    refs0=refs()
    summary=dict(sha256=refs0,script_sha256=sha(Path(__file__)),args=vars(args),clips={})
    if args.solve:
        out=P/'results'
        if out.exists():out=P/('recheck_'+str(time.time_ns()))
        out.mkdir()
    try:
        for c in ['rise','seat']:
            a,m,states,old=staticdata(c)
            summary['clips'][c]=public(states)
            print(c,summary['clips'][c],flush=True)
            if not args.solve:continue
            f=states['full']
            save(out,c+'_states.csv',[dict(clip=c,frame=i+1,gate=f['gate_max'][i],height_mm=m['height'][i]*1000,auto_plane_mm=f['plane'][i]*1000,sit=f['sit'][i],hipL=m['hipL'][i],hipR=m['hipR'][i])for i in range(len(a))])
            if c=='rise':one(c,13,a,states,old,out,args.longer)
            if c=='seat'and args.seat:
                for key in (19,64,117):one(c,key,a,states,old,out,args.longer and key==117)
        assert refs()==refs0
        summary['seconds']=time.perf_counter()-stamp
        if args.solve:(out/'state.json').write_text(json.dumps(summary,indent=1),encoding='utf8')
    except BaseException:
        if args.solve:(out/'error.log').write_text(traceback.format_exc(),encoding='utf8')
        raise
if __name__=='__main__':main()
