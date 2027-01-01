"""Read-only checks for an extracted archive. From any working directory: python QA/verify.py"""
from pathlib import Path
import hashlib, csv, json, gzip
P=Path(__file__).resolve().parent
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def read(name):
    return json.loads((P/name).read_bytes())
def check():
    for item in (P/'baseline.sha256').read_text('utf8').splitlines():
        expected,rel=item.split('  ',1)
        assert sha(P.parent/rel)==expected,rel
    m=read('summary.json')
    c=read('../Motion/clips.json')
    bridge=read('bridge-all.json')
    legacy=read('legacy45.json')
    assert legacy['tested']==legacy['identical']==673 and legacy['pass']
    assert set(bridge)==set(m['clips'])==set(r['id'] for r in c)
    A=P.parent/'Site'/'assets'
    with (P/'frames.csv').open(encoding='utf-8-sig',newline='')as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==2*sum(x['frames']for x in c)
    for i,take in enumerate(c):
        key=take['id']
        rec=bridge[key]
        actual=gzip.decompress((A/'lab'/(key+'.gz')).read_bytes())
        assert rec['sha256']==hashlib.sha256(actual).hexdigest()==sha(P.parent/'Motion'/(key+'.bin'))
        assert rec['maxJointMatrixDifference']==rec['maxRawDelta']==0
        assert rec['frames']==take['frames']
        for mode in ['raw','auto']:
            rr=[r for r in rows if r['id']==key and r['mode']==mode]
            assert list(range(take['frames']))==[int(r['index'])for r in rr]
            met=m['clips'][key][mode]['metrics']['major']
            for metric,gate in [('visible',1),('major',2),('severe',3)]:
                assert met[metric]==sum(int(r['primary_visible_class'])>=gate for r in rr)
            for file,dig in m['metadata'][i][mode]['inputSHA'].items():
                path=P.parent/'Motion'/file if file.endswith('.bin') else A/file if file=='character.glb.gz'else A/'lab'/file
                assert sha(path)==dig,path
    for split in ['dev','holdout']:
        for mode in ['raw','auto']:
            rr=[r for r in rows if r['split']==split and r['mode']==mode]
            met=m[split][mode]['metrics']['major']
            assert met['major']==sum(int(r['primary_visible_class'])>=2 for r in rr)
            assert met['geom']==sum(int(r['primary_geometry'])>0 for r in rr)
    assert len(read('peaks.json')['shots'])==len([t for t in c if t['split']=='holdout' and m['clips'][t['id']]['auto']['metrics']['major']['peak']>0])
    assert (P/'Peaks.png').read_bytes().startswith(b'\x89PNG')
    assert '__PAYLOAD__' not in (P/'index.html').read_text('utf8')
    assert (P/'验收.md').is_file()
    print(json.dumps(dict(clips=len(c),rows=len(rows),legacy=legacy['tested'],inputs='verified',baseline=sha(P/'baseline.sha256'))))
if __name__=='__main__':check()

