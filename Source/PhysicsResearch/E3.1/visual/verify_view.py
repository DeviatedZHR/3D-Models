"""Read-only validation of one run of the E3.1 renderer. No solver or browser launch."""
from pathlib import Path
import hashlib,sys,json,argparse
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(name,clip):
    p=D/(name+'.json')
    d=json.loads(p.read_bytes())
    assert d['id']==clip
    for key,h in d['source'].items():
        tag='C' if key=='A' else key
        assert digest(D.parent/'pack'/(clip+'_'+tag+'.npz'))==h
    for key,h in d['references']['frozen'].items():
        assert digest(ROOT/'V49'/key)==h,key
    for key,h in d['references']['visual'].items():assert digest(D/key)==h,key
    assert digest(ROOT/'V49/Baseline.sha256')==d['references']['manifest']
    return d
def main():
    args=argparse.ArgumentParser()
    args.add_argument('--tag',default='')
    opts=args.parse_args()
    suffix='-'+opts.tag if opts.tag else ''
    size=0
    for clip,n,frame in [('seat',125,64),('rise',181,13)]:
        d=read('play-'+clip+suffix,clip)
        assert all(d['controls'].values())
        assert len(d['records'])==len(d['source'])
        base=None
        for stage,r in zip(d['source'],d['records']):
            z=r['summary']
            assert z['label']==stage and z['total']==n and z['shown']==len(r['rows'])
            assert len(z['missing'])==z['skipped']==n-z['shown']
            assert abs(z['nominal_ms']-1000*n/24)<1e-6
            shown=[t['frame'] for t in r['rows']]
            assert shown==sorted(set(shown)) and shown[0]==1 and shown[-1]==n
            assert set(shown).symmetric_difference(range(1,n+1))==set(z['missing'])
            assert all(b['frame']-a['frame']==1+b['skip'] and b['t_ms']>a['t_ms'] for a,b in zip(r['rows'],r['rows'][1:]))
            pixels=[t for t in r['rows'] if t['frame']>1 and t['skip']==0]+r['offline']['supplement']
            m={t['frame']:t['rgb_mean_abs'] for t in pixels}
            assert len(m)==len(pixels)==n-1 and set(m)==set(range(2,n+1))
            assert all(0<=v<=255 for v in m.values()) and sum(m.values())>0
            if base is None:base=m
            k=max(m,key=lambda f:m[f]-base[f])
            print(clip,stage,'frames',len(shown),'/',n,'clock %.3f s'%(z['actual_ms']/1000),
                  'MAE p95 %.3f max %.3f at F%03d'%(r['offline']['p95_MAE'],max(m.values()),max(m,key=m.get)),
                  'largest increase vs A %+.3f at F%03d'%(m[k]-base[k],k))
        name='E31-'+clip+f'-F{frame:03}-A-'+list(d['source'])[-1]+suffix
        c=read(name,clip)
        assert c['source']==d['source'] and c['frame']==frame
        assert digest(D/(name+'.jpg'))==c['sha256']
        assert max(c['max_position_error_mm'].values())<.01
        assert c['near640x480']['A_return']==0 and c['near640x480']['A_candidate']>0
        assert c['size']==(D/(name+'.jpg')).stat().st_size
        size+=c['size']
    print('JPEG bytes',size)
    assert size<=3*1024*1024
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    main()

