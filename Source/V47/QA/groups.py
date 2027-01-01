"""V46 adapter for the previous triangle audit. Preserve the V45 primary definitions."""
import sys, json, gzip, numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
Q=P.parent
import model,run,supplement
from model import digest
site=Q/'Site'/'assets';check=Q/'Check';motion=Q/'Motion'
orig=json.loads((motion/'clips.json').read_bytes())
cross=json.loads((check/'clips.json').read_bytes())
main=[c for c in orig if c['id']=='seat']+cross
extra=[c for c in orig if c['id'] not in {x['id']for x in main}]
old={c['id'] for c in orig}
def path(c):
    return motion if c['id']in old else check
def layer(c,mode):
    return (site/'v45') if mode=='V45' else (site/'lab') if c['id']in old else (check/'lab')
def select(c,mode):
    class Folder:
        def __truediv__(self,x):return layer(c,mode)if x=='lab' else site/x
    model.M=run.M=path(c)
    model.A=run.A=Folder()
    if mode!='raw':
        assert all((layer(c,mode)/(c['id']+'-'+s+'.gz')).exists() for s in ['pose','collision'])
        compressed=layer(c,mode)/(c['id']+'.gz')
        if compressed.exists():assert gzip.decompress(compressed.read_bytes())==(path(c)/(c['id']+'.bin')).read_bytes()
def items(mode,keys):
    return [c for c in main+extra if ((not keys and c in main) or c['id'] in keys or 'all' in keys) and (mode!='V45' or c['id']in old)]
def actual(mode):
    return 'raw' if mode=='raw' else 'auto'
def process(mode,keys):
    z=model.load()
    o=P/mode
    o.mkdir(exist_ok=True)
    for c in items(mode,keys):
        select(c,mode)
        run.check(c,z,actual(mode),o,7)
if __name__=='__main__':
    process(sys.argv[1],sys.argv[2:])

