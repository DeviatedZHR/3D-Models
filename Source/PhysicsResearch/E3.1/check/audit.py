"""Uniform entry for A, C, C1. Preserve the original E0 cross-check for A only."""
import argparse,traceback
import run as core
from decoder import P,FRAMES,record,digest,json
def not_reference(rows,ref,hand=False):
    assert rows and all(r['stage'] in ('C','C1')for r in rows)
    return dict(fields=0,max_error=None,by_field={},failures=0,examples=[],scope='Reference cross-check applies only to A')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('clip',choices=FRAMES)
    ap.add_argument('stage',choices=['A','C','C1'])
    ap.add_argument('--out')
    a=ap.parse_args()
    dest=P/(a.out or a.clip+'_'+a.stage)
    assert dest.resolve().parent==P
    dest.mkdir()
    try:
        record(P/'audit.py')
        if a.stage!='A':
            # run.py's original reference-only reducer assumes at least one A row.
            # For independent candidates there are no rows tied to the historical table.
            core.compare=not_reference
            f=P.parent/'pack'/f'{a.clip}_{a.stage}.npz'
            assert digest(f)==json.loads(record(f.with_suffix('.json')).read_bytes())['sha']
        core.run(a.clip,a.stage,dest)
    except BaseException:
        with (dest/'first-error.txt').open('x',encoding='utf8')as f:f.write(traceback.format_exc())
        raise
if __name__=='__main__':main()
