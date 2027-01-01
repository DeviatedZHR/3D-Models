"""Run the inner-sleeve prediction separately. Compare only collision lines before and after, without installing a dress correction."""
from pathlib import Path
import json,numpy as np,runpy,sys,time,hashlib
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:];cases=args or ('turnleft','sit32','rise32','wavefull','speed396')
file=p/'frozen396/tight.py'
def sha(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
for n in cases:
 x=p/(n+'_x');z=p/(n+'_z');result=p/('post_'+n)
 assert (p/('retest_'+n+'.json')).is_file()
 sys.argv=['blender','--',str(x),str(z),str(result)]
 print('predict',n,flush=True)
 # Stop at the explicitly separate skirt module. No skirt or rig operation in this test.
 part,sep,_=file.read_text('utf8').partition('# Sag to the support surface.')
 assert sep and 'log[k]=[first,last]' in part
 scope={'__file__':str(file),'__name__':'_prediction_'}
 exec(compile(part,str(file),'exec'),scope)
 h={str(k):v for k,v in scope['log'].items()}
 values=np.array((h['4'],h['5'])).sum(axis=0)
 meta=dict(name=n,source_cache=sha(z.with_suffix('.npz')),sample_cache=sha(x.with_suffix('.npz')),technique=sha(file),pairs=values.sum(axis=1).tolist(),frames=(values>0).sum(axis=1).tolist(),per_side=h)
 print(n,meta['frames'],meta['pairs'],flush=True)
 (p/('predict_'+n+'.json')).write_text(json.dumps(meta,indent=1),'utf8')
