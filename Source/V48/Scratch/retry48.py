"""Run Blender / Film / Browser from final extracted project after its numerical solve. Archive entry remains unchanged."""
import sys,shutil
from pathlib import Path
p=Path(__file__).resolve().parent/'Isolated'
sys.path.insert(0,str(p/'V48/Release'))
import retest48 as task
out=p/'Receipts'
early=out/'InitialConcurrent'
early.mkdir(exist_ok=True)
for n in ('Blender','Browser','Films'):
 if not (early/(n+'.txt')).exists():shutil.copyfile(out/(n+'.txt'),early/(n+'.txt'))
assert task.sha(task.root/'Anatomy/Delta/seat.npz')==task.sha(p.parent.parent/'Anatomy/Delta/seat.npz')
with task.cf.ThreadPoolExecutor(3)as pool:
 jobs=[pool.submit(task.web),pool.submit(task.editions),pool.submit(task.run,'Films','Show/verify48.py')]
 for f in jobs:f.result()
print('All three repeated OK')
