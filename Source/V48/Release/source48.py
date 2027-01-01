"""Read-only relationship check. The playback/repack paths never need a predecessor."""
from pathlib import Path
import hashlib,json,sys
d=Path(__file__).resolve().parent;q=d.parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
baseline=q.parent/'V47';m=q/'Baseline/V47.sha256'
items=[row.split('  ',1) for row in m.read_text('utf8').splitlines()]
assert sha(m)==sha(baseline/'SHA256SUMS.txt')
diff=[k for h,k in items if h!=sha(baseline/k)]
assert not diff,diff
new={k:sha(q/k)==h for h,k in items if (k.endswith('.bin') and k.startswith(('Motion/','Check/','Show/','Research/','Overhead/'))) or k in ['Motion/rig156.json','Anatomy/body.npz','Anatomy/shorts.npz','Site/assets/character.glb.gz','Site/assets/FaceSDF.png','Site/assets/Iris.png','Site/assets/FaceNeutral.png','Site/assets/full.gz','Site/assets/turn.gz','Site/assets/full-contact.gz','Site/assets/turn-contact.gz']}
assert all(new.values())
r=dict(predecessor='V47-P1',manifest=sha(m),verified=len(items),changed=diff,carried=new)
(d/'source48.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),'utf8')
print(len(items),len(new),diff)
