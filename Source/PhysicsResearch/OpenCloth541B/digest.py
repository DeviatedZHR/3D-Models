from analyse import *
from pathlib import Path
import hashlib,json
a,b=load('B1',1),load('T3',1)
for t in [a,b]:assert np.array_equal(t.index,np.arange(1369)/8)
for k in ['0938_self','0939_self','in_short','out_in','out_body','in_body','0948_out','0950_out','0948_0950','out_side','out_mid','0948_unconnected','0950_unconnected']:
 assert b[k].sum()==0,(k,b[k].sum())
protected=['0009','0010','body','0943','0941','0942','0949','0937','0954','0958','0000','short']
assert all((b[k+'_offset'].dropna()==0).all()for k in protected)
assert b.vf.min()>1.5
r=root/'Results'
for k,t in [('B1',a),('T3',b)]:t.to_csv(r/(k+'-full.csv'))
lines={}
for tag,v in [('B1',a),('T3',b)]:
 lines[tag]=dict(gap=float(v.vf.min()),frame=float(v.vf.idxmin()),thin=int((v.vf<1).sum()),outer_middle=int((v.out_mid>0).sum()),inter_frames=int((v.loc[::8].out_mid>0).sum()),p99=float(v[['0938_p99','0939_p99']].to_numpy().mean()),over20=int(v[['0938_hi','0939_hi']].loc[37].sum()),peak={k:float(v[k+'_offset'].max())for k in ['in','out','0948','0950','0938','0939']})
print(lines)
files=[root/'B1-source.blend',next(root.glob('*-T3.blend'))]
lines['sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
lines['unchanged_positions_172']=protected
lines['changed_raw_pair_counts']={k:int((a[k]!=b[k]).sum())for k in a.columns if '_'in k and k.split('_')[-1]not in ['mse','hi','offset','p95','p99']and (a[k]!=b[k]).any()}
lines['solver']={}
for name in ['ppf/ppfFlow','ppf/ppfB','ppf/ppfSoft','silk1','silk2']:
 raw=np.load(root/'Temp'/(name+'.npz'))
 lines['solver'][name]={k:raw[k].item()for k in raw if raw[k].ndim==0}
(r/'checks.json').write_text(json.dumps(lines,ensure_ascii=False,indent=2),encoding='utf8')
print(lines['changed_raw_pair_counts'])