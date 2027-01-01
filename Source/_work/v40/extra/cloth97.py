from pathlib import Path
import bpy,numpy as np,runpy,json
p=Path(__file__).resolve().parent
d=runpy.run_path(str(p/'holdtest.py'))
s=d['begin']('held')
d['d']['module'](d['g'],'apply')['install'](s,p/'xpbd.npz')
A=json.loads((p.parent/'survey.json').read_text('utf8'))
names=np.load(p/'xpbd.npz')['names']
rec=json.loads((p.parent/'rec.json').read_text('utf8'))
objs={str(i):s.objects[x['n']]for i,x in enumerate(A)if x['n']in names}
print(list(objs),flush=True)
geo=d['d']['geo']
data={i:np.empty((97,rec[i][0],3),'f')for i in objs}
for k in range(97):
 s.frame_set(701+k)
 for i,o in objs.items():data[i][k]=geo(o)*.001
np.savez(p/'cloth97.npz',**data)
print([(k,x.shape)for k,x in data.items()],flush=True)

