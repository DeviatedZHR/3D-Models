"""Compare an independent replay of the same source under another ID against the frozen output."""
from pathlib import Path
import json,hashlib,argparse,os
from test import check
import test
def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('duplicate',type=Path)
    p.add_argument('--original',default='back')
    opts=p.parse_args()
    here=Path(__file__).resolve().parent
    site=opts.duplicate.resolve()/'Site'
    test.site=site
    take=site/'assets'/'lab';orig=here.parent/'Site/assets/lab'
    [clip]=json.loads((take/'clips.json').read_bytes())
    expected=next(row for row in json.loads((orig/'clips.json').read_bytes()) if row['id']==opts.original)
    assert clip['split']=='extra' and clip['id']!=expected['id']
    digests={}
    for suffix in ['.gz','-caps.gz','-pose.gz','-collision.gz','-body.gz']:
        a=(take/(clip['id']+suffix)).read_bytes()
        b=(orig/(expected['id']+suffix)).read_bytes()
        assert a==b,suffix
        digests[suffix]=hashlib.sha256(a).hexdigest()
    check('lab',label='Extra')
    report=dict(original=expected['id'],rebuild=clip['id'],input_sha256=clip['sha256'],packets_sha256=digests)
    (here/'extra_result.json').write_text(json.dumps(report,indent=2),'utf8')
    print('All five streams byte-identical. Extra runtime checked.')
if __name__=='__main__':run()
