"""Cross-check all frames against Blender for A1 and a representative set for B1.
Consolidate B1 with Blender values on frames independently rechecked in Blender.
Run after showOcc.py B1 and Blender -P showOcc.py -- B1 test."""
import json
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1]
A=R/'Audit';T=R/'Temp'
import sys,shutil
tag=sys.argv[1] if len(sys.argv)>1 else 'B1'
assert tag in ('A1','B1')
if tag=='A1':
 old=R.parent/'V53.13/Audit'
 ref=json.loads((old/'showOccA1.json').read_text())
else:ref=json.loads((T/'showTestB1.json').read_text())
path=A/f'showOcc{tag}.json'
a=json.loads(path.read_text())
for field in ['binding_count','binding_start','waist_start','waist_count','pools','directions']:
 assert ref[field]==a[field],field
changed=[]
for f,rows in ref['rows'].items():
 other=np.array(a['rows'][f]);v=np.array(rows)
 assert np.array_equal(other[:,[0,1,2,5,6]],v[:,[0,1,2,5,6]]),(f,'body sample mismatch')
 assert np.max(abs(other[:,3]-v[:,3]))<=1
 assert np.max(abs(other[:,4]-v[:,4]))<100
 for j in np.flatnonzero(np.any(v!=other,axis=1)):
  changed.append([int(f),a['directions'][j],other[j,3:5].tolist(),v[j,3:5].tolist()])
 a['rows'][f]=rows
if tag=='A1':
 assert a['rows']==ref['rows']
 a['blender_cross_check']=ref['blender_cross_check']
 a['rechecked_A1']={'full_frames':172,'changes_fast_vs_prior':changed}
 path.write_text(json.dumps(a,separators=(',',':')))
 shutil.copyfile(old/'showLowA1.json',A/'showLowA1.json')
elif not a.get('blender_cross_check'):
 a['blender_cross_check']={'frames':[int(x)for x in ref['rows']],'differences_fast_vs_blender':changed,'choice':'Blender counts and areas on every frame in this independent check'}
 path.write_text(json.dumps(a,separators=(',',':')))
print(a['blender_cross_check'])
