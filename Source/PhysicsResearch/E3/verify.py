"""Read-only regression and fingerprint checks. --export writes unified tables once."""
import csv, json, sys, hashlib, os
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
if not __debug__: raise RuntimeError('assertions required')
def read(s):return json.loads((P/s).read_bytes())
def rows(s):
    with (P/s).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
checked={}
def check(p,h):
    p=p.resolve()
    if p not in checked:
        with p.open('rb') as fp: checked[p]=hashlib.file_digest(fp,'sha256').hexdigest()
    assert checked[p]==h,(str(p),checked[p],h)
def verify(d,base=ROOT):
    for k,h in d.items():
        if k.startswith('PhysicsResearch/E3/'):f=P/k[len('PhysicsResearch/E3/'):]
        elif k=='PhysicsResearch/surface.py':f=P.parent/'surface.py'
        else:f=base/k
        check(f,h)
def combine():
    merged={}
    for key in ['totals','groups','hand_summary','hands','detail','seams','risk','interpolation']:
        def path(c):
            if key=='interpolation':return ('dataC' if c else 'data')+'/interpolation.csv'
            return ('check/tempo/' if c else 'check/audit/')+key+'.csv'
        x,y=rows(path(False)),rows(path(True))
        assert [r for r in x if r['stage']!='B']==[r for r in y if r['stage']!='B'],key
        merged[key]=x+[dict(r,stage='C') for r in y if r['stage']=='B']
    merged['fidelity']=[dict(candidate=stage,**{k.replace('_B_', '_candidate_').removesuffix('_B')+('_candidate' if k.endswith('_B') else ''):v for k,v in r.items()}) for name,stage in [('audit','B'),('tempo','C')] for r in rows('check/'+name+'/fidelity.csv')]
    merged['centers']=[r for r in merged['hands'] if r['frame']==r['center']]
    return merged
def main():
    verify(read('data/references.json'))
    verify(read('test1/ik.json')['sha'],P)
    for d,k in [('ik','polish'),('tempo','tempo')]:check(P/(k+'.py'),read(d+'/run.json')['sha'])
    v=read('v50/data/summary.json')
    verify(v['fingerprints'])
    meta=read('v50/witness/repro.json')
    for n in ['probe','loadpath']:check(P/'v50'/(n+'.py'),meta[n+'_sha256'])
    check(P/'v50/data/summary.json',meta['source'])
    assert [m['body_self_pairs'] for m in v['measurements']]==[0,0,360,360,30,30]
    for name in ['audit','tempo']:
        d='check/'+name+'/'
        z=read(d+'validation.json')
        verify(z['sha256']);verify(read(d+'detail.json')['geometry'])
        check(P/'check/aggregate.py',read(d+'summary.json')['fingerprint'])
        assert z['risk']['fields']+z['hands']['fields']==12390
        assert not z['risk']['failures'] and not z['hands']['failures']
    for clip in ['seat','wrist','rise']:
        raw=np.fromfile(ROOT/'V49/Motion/Clips'/(clip+'.bin'),'<f4').reshape(-1,156,7)
        with np.load(P/'data'/(clip+'.npz')) as ab,np.load(P/'dataC'/(clip+'.npz')) as ac:
            assert ac['slot_B'].item()=='E3-C'
            for key in ab.files:
                if key.startswith('A_') or key in ['frames','anim_orig']:assert np.array_equal(ab[key],ac[key])
            for d in [ab,ac]:
                orig=raw[d['frames']-1]
                assert np.array_equal(orig,d['anim_orig'])
                fixed=list(range(37))+[63]+list(range(90,156))
                assert np.array_equal(orig[:,fixed],d['anim'][:,fixed])
    m=combine()
    for stage in 'ABC':
        t=next(r for r in m['totals'] if r['stage']==stage and r['clip']=='all')
        assert int(t['frames'])==63 and int(t['inside_gt2_frames'])==(56 if stage=='A' else 0)
        detail=[r for r in m['detail'] if r['stage']==stage]
        half=[r for r in m['interpolation'] if r['stage']==stage]
        assert len(half)==112 and len(detail)==126
        assert not int(t['lower_self_sideframes'])
        print(stage, 'peak',t['peak_depth_mm'],'triangle pairs',sum(int(r['pairs_strict']) for r in detail),'midpoint hits',sum(int(r['inside'])>0 for r in half))
        if stage!='A':
            assert all(float(r['depth_max_mm'])==0 and int(r['pairs_strict'])==0 for r in detail)
            assert all(int(r['inside'])==0 for r in half)
    if '--numeric' not in sys.argv:
        total=0
        for sub,images in [('visual',['E3-seat-F064']),('visualC',['E3C-rise-F013','E3C-seat-F064'])]:
            path=P/sub
            for f in images+['render-check']:
                info=read(path/(f+'.json'))
                ref=info['references'];verify(ref['frozen'],ROOT/'V49');verify(ref['visual'],path)
                check(ROOT/'V49/Baseline.sha256',ref['manifest'])
                if f=='render-check':
                    assert info['pass'] and all(t['Arestored'] and t['prevNext'] for t in info['tests'])
                    continue
                image=path/(f+'.jpg')
                check(image,info['sha256'])
                check(P/('dataC' if sub=='visualC' else 'data')/(info['id']+'.npz'),info['source'])
                assert info['near640x480']['A_return']==0 and info['near640x480']['A_B']>0
                assert max(info['max_position_error_mm'].values())<.001
                assert image.stat().st_size==info['size'] and image.read_bytes()[:2]==b'\xff\xd8'
                total+=info['size']
        assert total<=3*1024**2
        print('3 JPEGs, total bytes',total)
    print('SHA-256 files verified',len(checked),'of which V49 and V50:',*[sum(p.is_relative_to(ROOT/v) for p in checked) for v in ['V49','V50']])
    out=P/'summary'
    if '--export' in sys.argv and not out.exists():
        out.mkdir()
        for key,r in m.items():
            with (out/(key+'.csv')).open('x',encoding='utf-8-sig',newline='') as f:
                w=csv.DictWriter(f,fieldnames=r[0]);w.writeheader();w.writerows(r)
    if out.exists():
        for k,r in m.items():assert rows(out/(k+'.csv'))==r,k
    print('PASS evidence integrity only, not acceptance')
if __name__=='__main__':main()

