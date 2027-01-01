"""One metric for the entire collar band, with the same current F171 surface."""
import numpy as np,sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
k='Q0937'if 'trial'in sys.argv else 'R0937'
audit='Temp'if k=='Q0937'else 'Audit'
geom='clothFormal_0937.npz'if 'final'in sys.argv else f'cloth_{k}.npz'
d=np.load(R/'Temp'/geom)
f=d['idx'];idx=d['li'][f];p=d['p'][idx]
dp=np.linalg.norm(p-np.roll(p,1,1),axis=2);assert np.min(dp)>0
row=[]
for tag in ('0937',k):
 c=np.load(R/'Temp'/('clothUV_'+tag+'.npz'))
 xy=c['uv'][f]*c['res']/c['ppm']
 du=np.linalg.norm(xy-np.roll(xy,1,1),axis=2)
 ratio=du/dp
 i,j=np.argwhere((idx==225)&(np.roll(idx,1,1)==223))[0]
 result={'id':tag,'charts':int(c['charts']),'edge_quantiles_p0_1_5_50_95_99_100':np.percentile(ratio,[0,1,5,50,95,99,100]).tolist(),'physical_223_225':float(dp[i,j]),'uv_223_225':float(du[i,j]),'over_1_33_or_under_0_75':int(((ratio>1.33)|(ratio<.75)).sum())}
 row.append(result);print(result)
out={'roll_sha':str(np.load(R/'Temp/cloth_R0937.npz')['roll']) if k=='R0937'else None,'method':'F171 full lapel roll, all triangle edges incl. duplicated internal edges, old and rebuilt UV measured on the same current surface','mesh':geom,'values':row}
(R/audit/'cloth541roll.json').write_text(json.dumps(out,indent=1),'utf8')
path=R/audit/f'clothUV_{k}.json';stats=json.loads(path.read_text('utf8'));stats.update(development_seeds=1593,previous=155);path.write_text(json.dumps(stats,indent=1),'utf8')
