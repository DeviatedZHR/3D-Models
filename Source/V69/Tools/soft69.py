"""Reuse the original V45 Bandai time range and R1 FK with the X2 foot-support matcher."""
from pathlib import Path
import sys,json,hashlib,numpy as np
here=Path(__file__).resolve().parents[1];root=here.parent
sys.path[:0]=[str(root/'V49/Motion'),str(root/'V65/Tools')]
from leg65_match import adapt
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
raw=root/'V45/Motion/sources/bandai/dataset-2_walk_feminine_001.bvh'
assert sha(raw)==sha(root/'V49/Motion/sources/bandai'/raw.name)
cache=root/'V57/Tools/b57Soft.npz'
assert sha(cache)==json.loads((root/'V57/Audit/b57Soft.json').read_bytes())['npz_sha256']
d={k:v[36:120].copy() for k,v in np.load(cache).items()}
assert abs(d['source_frames'][0]-45)<.01 and abs(d['source_frames'][-1]-149)<.4
d=adapt(d,np.load(root/'V58/Tools/rig.npz'),True)
out=here/'Temp/takes-soft.npz'
np.savez_compressed(out,**d)
row=dict(source=raw.name,path=raw.relative_to(root).as_posix(),sha256=sha(raw),source_fps=30,range=[45,149],frames=len(d['root']),fps=24,root_xy=d['root'][:,:2].tolist(),yaw_z=d['yaw'].tolist(),retarget_sha256=sha(out),fk=sha(cache),credit='© 2022 Bandai Namco Research Inc. All Rights Reserved. CC BY-NC 4.0. X2 rig, cropped and retargeted.')
(here/'Audit/leg65_sources.json').write_text(json.dumps(dict(soft=row),indent=1),'utf8')
print(d['root'][::15])
