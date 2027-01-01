"""Verify the HOLD selection and compare heading changes to S1 before Blender import."""
from pathlib import Path
import hashlib,json,numpy as np
base=Path(__file__).resolve().parents[1]
def read(name):return json.loads((base/'Audit'/(name+'.json')).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def heading(d):
 y=np.rad2deg(d['yaw']);dy=np.diff(y)
 return dict(frames=len(y),net_deg=float(y[-1]-y[0]),range_deg=float(np.ptp(y)),
             total_absolute_deg=float(np.abs(dy).sum()),peak_deg_per_second=float(abs(dy).max()*24),
             peak_interval_start=int(abs(dy).argmax()))
v57=base.parent/'V57/Tools'
assert sha(base/'Tools/stride56.py')==sha(v57/'stride56.py')
assert sha(base/'Tools/rig.npz')==sha(v57/'rig.npz')
r=dict(dataset='HOLD',attribution='RAI Institute and Boston Dynamics',url='https://github.com/rai-opensource/hold',license='CC BY 4.0',
       note='Heading from the smoothed pelvic and shoulder axes at 24 fps. Converted to a dressed skeleton with the unchanged S1 shoe contact and leg IK solver. Geometric contacts in the final Blender scene are checked separately.',
       s1={k:heading(np.load(v57/(k+'.npz'))) for k in ('b57Left','b57Right','shuffle')},V58={})
for k,(fn,lo,hi,h) in read('spin-registration').items():
 src=base.parent/'V49/Motion/sources/hold'/fn
 assert sha(src)==h
 assert not any(lo<=b and hi>=a for a,b in read('spin-scan')[fn]['used'])
 f=base/'Tools'/(k+'.npz')
 d=np.load(f)
 assert np.array_equal(d['source_frames'],np.arange(lo,hi+1,5))
 m=read('stride-'+k)
 row=heading(d)
 assert not m['airborne']
 assert row['peak_deg_per_second']>max(x['peak_deg_per_second'] for x in r['s1'].values())
 row.update(source=fn,samples=[lo,hi],sha256=sha(f),airborne=m['airborne'],
            min_sole_distance_mm=m['min_shoe_distance_mm'],min_knee_distance_mm=m['min_knee_distance_mm'],
            max_contact_slip_mm=max(m[side]['slip_mm'] for side in 'LR'))
 r['V58'][k]=row
 print(k,row)
(base/'Audit/spin-locomotion.json').write_text(json.dumps(r,indent=2),'utf8')
