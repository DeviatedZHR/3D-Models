"""Held-out Bandai clips, full source duration. No check-specific solver settings."""
import arms56 as a
import json
rows=[]
for name,source in [('probeArmsA','dataset-1_bow_normal_001.bvh'),('probeArmsB','dataset-2_wave-both-hands_normal_001.bvh')]:
 d,r=a.transfer(a.lib/'sources/bandai'/source)
 a.np.savez_compressed(a.base/'Tools'/(name+'.npz'),**d)
 rows.append(r)
 print(name,r['frames'])
(a.base/'Audit/unseen-raw.json').write_text(json.dumps(rows,indent=1),'utf8')
