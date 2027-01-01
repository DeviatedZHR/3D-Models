from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parents[1];T=R/'Temp'
keys=['rollFormalA1','collarFormalB1','rollFormalB1']
tri=[np.load(T/f'{k}.npz') for k in keys]
assert all(a['sha'].item().startswith(b)for a,b in zip(tri,('d1c772ce','3d0d5d53','d1c772ce')))
data={'scope':'F171 0937, evaluated mesh, straight 3-D distances between two corresponding vertex indices. mm. Cross-sections can include folds; individual edges do not equal total lapel width.','order':['A1','B1 before correction','B1 revised'],'project_hash':[v['sha'].item()for v in tri]}
def row(u,j):return [float(np.linalg.norm(s['collar'][u]-s['collar'][j]))for s in tri]
tracks=[[129,132,139,144],[133,137,143,148],[138,141,147,152],[142,145,150,153],[146,149,158,157],[151,833,834,161],[220,222,224,233],[223,225,230,232],[227,226,228,235],[229,234,363,362],[236,365,366,364]]
for i in range(3):
 sub={f'{k[i]}-{k[i+1]}':row(k[i],k[i+1])for k in tracks}
 data[f'row{i+1}']=sub
 data[f'row{i+1}_median']=np.median(list(sub.values()),axis=0).tolist()
 print(i,sub,flush=True)
data['both_rows_path_sum']={str(t[0]):np.add(row(*t[:2]),row(*t[1:3])).tolist()for t in tracks}
data['both_rows_path_median']=np.median(list(data['both_rows_path_sum'].values()),axis=0).tolist()
(R/'Audit/collarWidths.json').write_text(json.dumps(data,indent=2),'utf8')




