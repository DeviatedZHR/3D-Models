"""Bind a new input folder to the unchanged V45 QA kernel."""
from pathlib import Path
import sys,json,hashlib
P=Path(__file__).resolve().parent
Q=P.parents[1]/'QA'
sys.path.insert(0,str(Q));sys.dont_write_bytecode=True
import model,run,supplement
from model import digest
M=P.parent/'Motion'
S=P.parents[1]/'Site'/'assets'
clips=json.loads((M/'clips.json').read_bytes())
assert all(c['split']=='holdout' for c in clips)
locked=json.loads((M/'manifest.json').read_bytes())['additional_holdout']
assert all(digest(M/(record['id']+'.bin'))==record['raw_sha256'] for record in locked)
class Assets:
    def __init__(self,mode):
        self.mode=mode
    def __truediv__(self,x):
        return P.parent/self.mode if x=='lab'else S/x

def evaluate(mode):
    assert mode in ['raw','D','E']
    for row in (Q/'baseline.sha256').read_text('utf8').splitlines():
        sha,name=row.split('  ',1)
        if name.startswith('QA/') and name.endswith(('.py','.md')):assert digest(Q.parent/name)==sha
    model.M=run.M=M
    model.A=run.A=Assets(mode)
    out=P/mode
    out.mkdir(exist_ok=True)
    z=model.load()
    side=supplement.prep(z)
    for c in clips:
        kind='raw' if mode=='raw' else 'auto'
        run.check(c,z,kind,out,7)
        supplement.measure(c,z,side,kind,out)
    paths=[*sorted(out.glob('*.npz')),*sorted(M.glob('*.bin')),M/'clips.json',M/'manifest.json',Q/'Protocol.md']
    if mode!='raw':
        paths.extend([P.parent/mode/(c['id']+'-'+group+'.gz') for c in clips for group in ('pose','collision')])
    (P/(mode+'.sha256')).write_text(''.join(digest(f)+'  '+f.relative_to(Q.parent).as_posix()+'\n' for f in paths),'utf8')
if __name__=='__main__':
    for mode in sys.argv[1:]:evaluate(mode)

