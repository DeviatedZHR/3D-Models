"""Place this file beside the extracted V48 folder. Pass a Blender executable as argument. This writes test outputs to the extracted copy."""
from pathlib import Path
import sys,hashlib
parent=Path(__file__).resolve().parent
root=parent/'V48'
if not root.is_dir() and (parent.parent/'V48').is_dir():
 root=parent.parent/'V48'
if not (root/'Release/retest48.py').exists():raise FileNotFoundError('Place this script beside V48, in a new extraction.')
if len(sys.argv)!=2:raise SystemExit('python -B serial48.py path/to/blender')
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
rows=[row.split('  ',1) for row in (root/'SHA256SUMS.txt').read_text('utf8').splitlines()]
assert all(sha(root/name)==h for h,name in rows),'The extraction was modified'
print('Verified',len(rows),'payloads')
sys.path.insert(0,str(root/'Release'))
import retest48 as r
r.run('Freeze','Release/freeze.py')
r.rebuild()
r.editions()
r.web()
r.run('Films','Show/verify48.py')
print('All checks passed')
