"""Read-only checks. Works in an unpacked lab placed next to the frozen V49 folder."""
from pathlib import Path
import sys,json,csv,hashlib
import numpy as np
P=Path(__file__).resolve().parent
def digest(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def obj(f):return json.loads(f.read_bytes())
def rows(f):
    with f.open(encoding='utf-8-sig') as h:return list(csv.DictReader(h))
def check():
    sources={}
    def add(p,expected):
        k=p.relative_to(P.parent).as_posix()
        if k not in sources:sources[k]=digest(p)
        assert sources[k]==expected,k
    remember={}
    for name in ['results','relief']:
        d=P/name;base=P if name=='results' else d
        r=obj(d/'run.json')
        assert r['static_body']['boundary_or_nonmanifold']==0
        for k,h in r['frozen'].items():add(P.parent/k,h)
        for k,h in r['tools'].items():
            if k=='experiment.py' and h!=digest(P/k):
                patch=b"os.environ['NUMBA_CACHE_DIR']=str(P/'cache_jit')\n"
                assert hashlib.sha256((P/k).read_bytes().replace(patch,b'',1)).hexdigest()==h
                rep=obj(P/'repeat.json')[name]
                assert rep['new_entry_sha256']==digest(P/k) and rep['outputs']==r['output_sha256']
                assert rep['seams_sha256']==digest(d/'seams.csv')
            else:assert digest(P/k)==h,k
        assert digest(d/'mapping.json')==r['mapping_sha256'] and digest(d/'zones.csv')==r['zones_sha256']
        map0=obj(d/'mapping.json')['seams']
        assert [m['pairs'] for m in map0.values()]==[33,35,92,42]
        z=rows(d/'zones.csv')
        for c,(a,b) in r['samples'].items():
            p=d/(c+'.npz')
            assert digest(p)==r['output_sha256'][c]
            with np.load(p,allow_pickle=False) as f:
                assert np.array_equal(f['frames'],np.arange(a,b+1))
                assert set(f.files)=={'frames','E1_938','E1_939','E2_938','E2_939'}
                for k in ('938','939'):
                    zon=[row for row in z if row['k']==k]
                    for stage in ('E1','E2'):
                        u=f[stage+'_'+k];cut=195 if stage=='E1' else 302
                        assert u.dtype==np.int16 and u.shape==(b-a+1,len(zon),3)
                        assert not u[:,[float(v['d_mm'])>=cut for v in zon]].any()
                        if stage=='E1':
                            if name=='results':remember[c,k]=u
                            else:assert np.array_equal(remember[c,k],u)
        assert len(rows(d/'local.csv'))==708 and len(rows(d/'half.csv'))==678
        s=rows(d/'seams.csv');assert len(s)==1888
        assert max(float(v['max_mm']) for v in s if v['stage'] in ['E1','E2'] and v['target']=='943')<.009
        pick=[float(v['max_mm']) for v in s if v['source']=='938' and v['frame']=='749']
        assert np.allclose(pick,[1.413925,117.975438,.007176,.007176],atol=1e-6)
        assert obj(base/'render-check.json')['pass']
    for file in ['risk_e0_summary.json','risk_summary.json','relief/risk_summary.json']:
        g=obj(P/file)
        assert g['ref_columns_checked']==19824 and g['ref_mismatches']==0
        for k,v in g['sha256'].items():
            if k.split('/')[0] in ['V48','V49']:add(P.parent/k,v)
            else:assert digest(P/k.split('/',1)[1])==v
    V=P.parent/'V49'
    known={s[66:]:s[:64] for s in (V/'Baseline.sha256').read_text('utf-8-sig').splitlines() if s}
    route=obj(V/'Runtime/routes.json')
    for k,v in known.items():
        if k.startswith('Runtime/') or k=='Validation/Runtime/edge.ps1' or k in route.values():add(V/k,v)
    for k,v in sources.items():
        if k.startswith('V49/') and k!='V49/Baseline.sha256':assert known[k[4:]]==v
    n=0
    for f in ['render-legacy-F749','render-guide-F038','relief/guard-render-legacy-F749']:
        meta=obj(P/(f+'.json'));p=P/(f+'.jpg')
        assert digest(p)==meta['sha256'] and meta['near640x480']['E0_return']==0
        assert meta['source']==digest((P/('relief' if '/' in f else 'results'))/(meta['id']+'.npz'))
        assert max(r['max_position_error_mm'] for r in meta['vertex_check'])<.01
        assert p.read_bytes()[:2]==b'\xff\xd8' and p.stat().st_size==meta['size']
        n+=p.stat().st_size
    assert n<=3*1024*1024
    v=rows(P/'anchors.csv');assert len(v)==238 and len(rows(P/'anchor_nodes.csv'))==8092
    assert sum(float(r['pin_peak_depth_mm'])>0 for r in v)==174
    assert len(rows(P/'summary.csv'))==744
    print('PASS',len(sources),'external SHA256, E0 at 19,824 fields, E1 equality, E2 limits and quantization, 3 JPEG',n,'bytes')
    return sources
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Remove -O')
    hashes=check();p=P/'references.json'
    if '--record' in sys.argv:
        with p.open('x',encoding='utf8') as f:json.dump(hashes,f,ensure_ascii=False,indent=1,sort_keys=True)
    if p.exists():assert obj(p)==hashes
    if (P/'SHA256SUMS').is_file():
        for line in (P/'SHA256SUMS').read_text('utf8').splitlines():
            assert digest(P/line[66:])==line[:64],line[66:]
        print('Package checksums passed')
