"""V49 E0–E2 independent triangle and visibility audit. Run as a separate process.

python -B -X utf8 PhysicsResearch/risk.py [--e0 | --probe]
No solver import. V49 Web + frozen streams + cache; V48 evaluator and reference table.
"""
import argparse, csv, hashlib, json, os, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RELIEF = os.environ.get('E2_VARIANT','')=='relief'
OUT = HERE/'relief' if RELIEF else HERE
DATA = HERE/'relief' if RELIEF else HERE/'results'

V49, V48 = ROOT/'V49', ROOT/'V48'
sys.dont_write_bytecode = True
os.environ['NUMBA_CACHE_DIR'] = str(HERE/'risk_numba')
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMBA_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name] = '1'
sys.path.insert(0, str(V48/'Quality'))
import numpy as np
import sections as a
import base

WEB, MOTION, CACHE = V49/'Model/Web', V49/'Motion/Clips', V49/'Cache'
SPANS = dict(legacy=(719,784), soft=(38,50), happy=(86,98), overhead=(1,13), guide=(32,44))
LABELS = list(a.grp) + list(a.extra)
SOURCES = {}
def fingerprint(p):
    k = p.relative_to(ROOT).as_posix()
    if k not in SOURCES:
        with p.open('rb') as f:
            SOURCES[k] = hashlib.file_digest(f, 'sha256').hexdigest()
    return SOURCES[k]

class Assets:
    def __truediv__(self, key):
        p = {'character.glb.gz': WEB/'character-static.glb.gz', 'model.json': WEB/'static-model.json',
             'full.json': WEB/'static-full.json', 'turn.json': WEB/'turn.json',
             'full.gz': MOTION/'full.gz', 'turn.gz': MOTION/'turn.gz',
             'full-contact.gz': CACHE/'Web/full-contact.gz', 'turn-contact.gz': CACHE/'Web/turn-contact.gz'}[key]
        fingerprint(p)
        return p

def load_scene():
    assets = Assets()
    # Preserve all V48 validation functions and substitute only the frozen, split inputs.
    a.model.A = a.motion.site = a.layers.site = base.site = assets
    a.motion.read_anim = lambda key: (MOTION/(key+'.bin'), np.fromfile(MOTION/(key+'.bin'), '<f4').reshape(-1,156,7))
    for sub in ('QA/model.py','QA/geometry.py','Validation/scan.py','Validation/rig.py',
                'Validation/layers.py','Validation/motion.py','Quality/base.py','Quality/sections.py',
                'Quality/layerFrames.csv','Site/assets/full.json'):
        fingerprint(V48/sub)
    for sub in ('body.npz','shorts.npz'):
        fingerprint(V49/'Physics/Anatomy'/sub)
    z = a.model.load()
    assert np.array_equal(z['pivot'], a.scan.pivot*1000)
    q, _, ranges = a.surfaces(V49/'Physics/Anatomy')
    pack = a.build(z,q)[0]
    return z, q, ranges, (*pack,*a.sections(z,pack))

def decode(scene, clip):
    z,q,ranges,_=scene
    path = MOTION/(clip+'.bin')
    n = path.stat().st_size//4368
    fingerprint(path)
    c = dict(id=clip, folder=MOTION, frames=n, fps=24)
    anim, parts, tracks, _, _=a.load48(z,c,CACHE/'SolverOutput')
    for phase in (['overlay'] if clip=='legacy' else ['pose','collision']):
        fingerprint(CACHE/'SolverOutput'/f'{clip}-{phase}.gz')
    fingerprint(CACHE/'Anatomy/Delta'/f'{clip}.npz')
    D=a.deltas(CACHE/'Anatomy',clip,ranges,n)
    assert len(D)==2
    ms=a.matrices(anim)
    def frame(i):
        m=ms[i]
        v=a.skin(a.fit(z['p'],parts,i),z['ids'],z['w'],m)
        a.model.apply(v,tracks.get(i,[]))
        b=a.shape(a.skin(q[0],q[1],q[2],m),D,i)
        return np.vstack((v,b))
    return frame

def evaluate(x,pack):
    g,vis = a.eval_sections(x,*pack)
    assert g.shape[0]==len(LABELS) and vis.shape[1]==8
    proj=vis[:,:,0].max(1)
    values=dict(pairs8=int(g[:8,0].sum()),risk8=float(proj[:8].max()),risk7=float(proj[[0,1,2,3,4,6,7]].max()))
    for j,k in enumerate(LABELS):
        values['pairs_'+k]=int(g[j,0])
        values['length_'+k]=float(g[j,1])
        values['plane_'+k]=float(g[j,2])
        values['risk_'+k]=float(proj[j])
        values['argView_'+k]=int(vis[j,:,0].argmax())
    return values

def aggregate(rows):
    def group(name):
        key='risk8' if name=='primary8' else 'risk7' if name=='other7' else 'risk_'+name
        peaks = [x[key] for x in rows]
        result=dict(ge12=sum(v>=12 for v in peaks),ge40=sum(v>=40 for v in peaks),
                    max_mm=round(max(peaks),6),p95_mm=round(float(np.percentile(peaks,95)),6))
        if name not in ('primary8','other7'):
            result['pairs']=sum(r['pairs_'+name] for r in rows)
            result['hits']=sum(r['pairs_'+name]>0 for r in rows)
        for t in (12,40):
            failure=next(((r['clip'],r['timeline']) for r in rows if r[key]>=t),None)
            result['first'+str(t)]=failure
        return result
    return dict(n=len(rows),seconds=sum(r['eval_s'] for r in rows),
                groups={k:group(k) for k in ('primary8','other7',*LABELS)})

def run():
    ap=argparse.ArgumentParser(description=__doc__)
    modes=ap.add_mutually_exclusive_group()
    modes.add_argument('--probe',action='store_true')
    modes.add_argument('--e0',action='store_true')
    opt=ap.parse_args()
    start=time.perf_counter()
    stages=['E0'] if opt.e0 or opt.probe else ['E0','E1','E2']
    scene=load_scene()
    ids={k:np.flatnonzero(scene[0]['obj']==k) for k in [938,939]}
    with (V48/'Quality/layerFrames.csv').open(encoding='utf-8-sig') as f:
        refs={(r['clip'],int(r['timeline'])):r for r in csv.DictReader(f) if r['version']=='48' and r['clip'] in SPANS}
    rows=[];bad=[];peakerr=0.;checks=0
    spans={'legacy':(749,749),'soft':(38,38)} if opt.probe else SPANS
    for clip,(lo,hi) in spans.items():
        frame=decode(scene,clip)
        tic=time.perf_counter()
        if len(stages)>1:
            p=DATA/(clip+'.npz')
            fingerprint(p)
            with np.load(p,allow_pickle=False) as f:
                out={k:f[k] for k in f.files if k=='frames' or k.startswith(('E1_','E2_'))}
            assert np.array_equal(out['frames'],np.arange(lo,hi+1))
            for stage in stages[1:]:
                for obj in ids:
                    d=out[f'{stage}_{obj}']
                    assert d.shape==(hi-lo+1,len(ids[obj]),3) and d.dtype==np.int16
        for t in range(lo,hi+1):
            i=t-(701 if clip=='legacy' else 1)
            raw=frame(i)
            for stage in stages:
                if stage=='E0': x=raw
                else:
                    x=raw.copy()
                    for obj,I in ids.items(): x[I]+=out[f'{stage}_{obj}'][t-lo]*.01
                then=time.perf_counter()
                metrics=evaluate(x,scene[3])
                sec=time.perf_counter()-then
                if stage=='E0':
                    ref=refs[(clip,t)]
                    assert int(ref['F'])==i+1
                    for key,v in metrics.items():
                        err=abs(v-float(ref[key]))
                        peakerr=max(peakerr,err);checks+=1
                        if err>5.1e-8:bad.append((clip,t,key,v,ref[key]))
                rows.append(dict(clip=clip,stage=stage,timeline=t,F=i+1,eval_s=round(sec,7),**metrics))
        print(clip,lo,hi,round(time.perf_counter()-tic,2),'s','bad',len(bad),bad[:1],flush=True)
        del frame
    elapsed=time.perf_counter()-start
    summary=dict(spans=spans,seconds=elapsed,ref_columns_checked=checks,ref_max_delta=peakerr,
                 ref_mismatches=len(bad),examples=bad[:10],sha256=SOURCES,stages={})
    for stage in stages:
        sub=[r for r in rows if r['stage']==stage]
        summary['stages'][stage]={c:aggregate([r for r in sub if c=='all' or r['clip']==c]) for c in ['all',*spans]}
        print(stage,summary['stages'][stage]['all']['groups']['sleeve_main'])
    if not opt.probe:
        prefix='risk_e0' if opt.e0 else 'risk'
        with (OUT/(prefix+'_frames.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
        (OUT/(prefix+'_summary.json')).write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
    print('total_s',round(elapsed,3),'max_diff',peakerr,'fields',checks)
    if bad:raise SystemExit('E0 did not match the frozen V48 reference')

if __name__=='__main__':run()
