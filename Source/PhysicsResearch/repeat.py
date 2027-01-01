"""Run the same two E2 readbacks serially. No output, compilation or scratch outside this lab."""
from pathlib import Path
import experiment as ex
import guard
import json,hashlib,csv,uuid
from surface import refit
def main():
    P=ex.P
    assert Path(refit._cache.cache_path).is_relative_to(P)
    results={}
    for variant in ('results','relief'):
        d=P/variant
        orig=json.loads((d/'run.json').read_bytes())
        if variant=='relief':ex.e2=guard.guard
        out=P/('repeat-'+variant+'-'+uuid.uuid4().hex[:8])
        ex.run(out)
        now=json.loads((out/'run.json').read_bytes())
        assert orig['frozen']==now['frozen']
        for key in ('mapping_sha256','zones_sha256','output_sha256'):assert now[key]==orig[key],key
        assert ex.sha(out/'seams.csv')==ex.sha(d/'seams.csv')
        results[variant]=dict(folder=out.name,inputs_identical=True,maps_identical=True,outputs=now['output_sha256'],seams_sha256=ex.sha(out/'seams.csv'),new_entry_sha256=now['tools']['experiment.py'],original_entry_sha256=orig['tools']['experiment.py'],runtime_s=now['total_s'])
        print(variant,'SAME',flush=True)
    if not (P/'repeat.json').exists():ex.write(P/'repeat.json',results)
if __name__=='__main__':main()
