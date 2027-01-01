"""Generate one mode at integer frames on the same posed WebGL assets."""
from groups import *
import details,projection,selfcheck
from time import perf_counter
def measure(mode,keys):
    assert mode in ['raw','V45','V46']
    z=model.load()
    out=P/mode
    out.mkdir(exist_ok=True)
    s=projection.support()
    tc,slot=projection.build(z,s)
    cfg=details.prepare(z,s)
    selfcfg=selfcheck.prepare(z,s)
    for c in items(mode,keys):
        select(c,mode)
        files=[path(c)/(c['id']+'.bin'),site/'character.glb.gz',Q/'Body'/'support.npz',site/'support.gz']
        if mode!='raw':files.extend(layer(c,mode)/(c['id']+'-'+tag+'.gz')for tag in ['pose','collision'])
        before={f.name:digest(f)for f in files}
        run.check(c,z,actual(mode),out,7)
        details.check(c,mode,z,s,cfg)
        selfcheck.go(c,mode,z,s,selfcfg)
        projection.measure(c,mode,z,s,tc,slot,7)
        assert before=={f.name:digest(f)for f in files},'Asset changed during measurement'
if __name__=='__main__':
    measure(sys.argv[1],sys.argv[2:])

