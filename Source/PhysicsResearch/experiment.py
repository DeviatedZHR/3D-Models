"""V49 local offline lab. python -B -X utf8 experiment.py --out results"""
from pathlib import Path
import sys,os,json,csv,hashlib,time,platform
P=Path(__file__).resolve().parent
for var in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS']:os.environ[var]='1'
sys.dont_write_bytecode=True
os.environ['NUMBA_CACHE_DIR']=str(P/'cache_jit')
import numpy as np, scipy,numba
import reader
from constraints import Mesh,norm,gap,mapping,e2
from surface import scene,closed
spans=dict(legacy=(719,784),soft=(38,50),happy=(86,98),overhead=(1,13),guide=(32,44))
parts=(938,939)
joints=[(938,943),(939,943),(943,940),(943,937)]
def sha(path):
    with open(path,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def write(path,obj):
    path.write_text(json.dumps(obj,indent=1,ensure_ascii=False,allow_nan=False,default=lambda o:o.item()),encoding='utf8')
def csvout(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def inputs():
    root=reader.root;arch=root/'Baseline.sha256'
    pins=P.parent/'工程管理'/'interfaces.json'
    info=json.loads(pins.read_bytes())
    assert sha(arch)==info['base_manifest']
    known={s[66:]:s[:64] for s in arch.read_text('utf-8-sig').splitlines() if s}
    used=set()
    for c in spans:used.update(reader.inputs(c))
    used.update(root/s for s in ['Rig/rig156.json','Rig/Blender/names.json','Rig/Blender/offsets.json','Rig/Blender/split.npz','Physics/reference.json','Motion/catalog.json'])
    out={}
    for f in sorted(used):
        h=sha(f);rel=f.relative_to(root).as_posix()
        if known.get(rel)!=h:raise ValueError(('frozen source',rel,h,known.get(rel)))
        if rel in info['base_pins']:assert h==info['base_pins'][rel]
        out['V49/'+rel]=h
    for f in (arch,pins,P.parent/'V48/QA/geometry.py',P.parent/'V48/Quality/layerFrames.csv',P.parent/'3D角色网页/基石少女-V50-服装结构及接触质量验收标准.md'):
        out[f.relative_to(P.parent).as_posix()]=sha(f)
    return out
def pack(x):
    q=np.rint(x*100)
    assert np.isfinite(q).all() and abs(q).max()<32767
    return q.astype('<i2')
def setup(out,meshes):
    seams={}
    for k,j in joints:
        a,b,ed,pts,w=mapping(k,j)
        dx,_,_=gap(k,j,reader.rest(k)*1000,reader.rest(j)*1000)
        seams[f'{k}-{j}']=dict(pairs=len(a),segments=len(ed),probes=len(dx),rest_max_mm=dx.max(),pairs_GLBloc=list(zip(a,b)),edges_GLBloc=ed.tolist())
    write(out/'mapping.json',dict(version='V49-E02.1',index='zero-based GLB local, fixed bind correspondences, linear edge samples at <=2 mm',seams=seams,sleeve={k:M.metadata() for k,M in meshes.items()},protection='0 mm anchored to 943. E1 <195 mm free. E2 <225 mm free, 225-302 tapered, >=302 untouched. 943/937/940/body/bones read only. No V50 data.'))
    csvout(out/'zones.csv',[dict(k=k,glb=i,node=h,d_mm=M.g[h],anchor943=dict(zip(M.pin,M.dest)).get(h,''),e1_mobile=int(0<M.g[h]<195),e2_mass_inv=M.mob[h],unpaired=int(h in M.exposed)) for k,M in meshes.items() for i,h in enumerate(M.inv)])
def load(c,frames):
    v=reader.read(c,frames)
    before=reader.read(c,frames,False,keys=(938,939,943,937,940))
    a=reader._load(c)[0][reader.frame_ids(c,frames)]
    R,B=reader.gl.matrices(a)
    return v,before,R,B
def run(out):
    t0=time.perf_counter()
    src=inputs()
    if out.parent!=P or out.exists():raise RuntimeError('Specify a fresh local output folder')
    out.mkdir()
    meshes={k:Mesh(k) for k in parts}
    setup(out,meshes)
    log=dict(frozen=src,tools={p.name:sha(p)for p in [Path(__file__),P/'surface.py',P/'reader.py',P/'constraints.py']},machine=[platform.platform(),sys.version,np.__version__,scipy.__version__,numba.__version__],samples=spans,static_body=closed(),mapping_sha256=sha(out/'mapping.json'),zones_sha256=sha(out/'zones.csv'),quant_mm=.01,dt=1/24)
    rows=[];tims=[];outputs={}
    for c,(lo,hi) in spans.items():
        frames=np.arange(lo,hi+1)
        t=time.perf_counter()
        X,Y,R,B=load(c,frames)
        loadtime=time.perf_counter()-t
        hist={};data={f'{stage}_{k}':[] for k in parts for stage in ('E1','E2')}
        for n,f in enumerate(frames):
            x={k:a[n]*1000 for k,a in X.items()};u={k:a[n]*1000 for k,a in Y.items()}
            row=dict(clip=c,frame=int(f),read_ms_per_frame=loadtime*1000/len(frames))
            t=time.perf_counter()
            e1={k:M.e1(x[k][M.ix],x[943][M.dest])for k,M in meshes.items()}
            row['e1_ms']=(time.perf_counter()-t)*1000
            t=time.perf_counter()
            body=scene((0,),x);coat=scene((940,944,946),x)
            e2out={}
            for k,M in meshes.items():
                lateral=R[n,1,:,0]*(1 if k==938 else -1)
                prior=hist[k]@R[n,1].T if k in hist else None
                y=e2(M,e1[k],x[943][M.dest],body,coat,lateral,prior)
                hist[k]=(y-e1[k])@R[n,1]
                e2out[k]=y
            row['e2_ms_incl_e1']=(time.perf_counter()-t)*1000+row['e1_ms']
            tims.append(row)
            for mode,sol in [('PRE',u),('E0',x),('E1',e1),('E2',e2out)]:
                z=sol if mode in ['PRE','E0'] else dict(x)
                if mode in ('E1','E2'):
                    for k,M in meshes.items():
                        delta=pack((sol[k]-x[k][M.ix])[M.inv])
                        data[mode+'_'+str(k)].append(delta)
                        z[k]=x[k]+delta*.01
                        assert not delta[M.g[M.inv]>=302].any()
                for k,j in joints:
                    ds,ii,jj=gap(k,j,z[k],z[j])
                    a,b=reader.seam(k,j)
                    rows.append(dict(clip=c,frame=int(f),stage=mode,source=k,target=j,probes=len(ds),node_median_mm=np.median(ds[:len(a)]),max_mm=ds.max(),p95_mm=np.percentile(ds,95),src_id=ii,dst_id=jj))
        np.savez_compressed(out/(c+'.npz'),frames=frames,**data)
        outputs[c]=sha(out/(c+'.npz'))
        print('Done',c,len(frames),round(time.perf_counter()-t0,2),'s elapsed',flush=True)
        del X,Y
    log.update(total_s=time.perf_counter()-t0,output_sha256=outputs)
    assert inputs()==src
    csvout(out/'timings.csv',tims);csvout(out/'seams.csv',rows);write(out/'run.json',log)
    for mode in ('PRE','E0','E1','E2'):
        print([r for r in rows if r['source']==938 and r['clip']=='legacy' and r['frame']==749 and r['stage']==mode][0])
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',default='results')
    run((P/ap.parse_args().out).resolve())

