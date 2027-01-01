from pathlib import Path
import json
from statistics import mean,median
p=Path(__file__).resolve().parent
q=json.loads((p/'Orbit.json').read_text('utf8'))
assert len(q['frames'])==288
tests=q['orderTests']
print('recording',q['device'],q['stats']['calls'],'groups',len(tests),'order changes')
if tests:
    for k in ['eight','thirtyTwo','max','total']:
        x=[t[k] for t in tests]
        print(k, 'max',max(x), 'median',median(x),'mean', round(mean(x),2))
    print('five largest changes',sorted(tests,key=lambda t:-t['total'])[:5])
    print('rows over 32 affecting > 0.1%:',len([t for t in tests if t['thirtyTwo']>.001*960*540]))
