"""Run this only inside the extracted copy. Logs and trial data go to the adjacent Receipts folder."""
from pathlib import Path
import concurrent.futures as cf,sys,hashlib,time,json,os,subprocess,numpy as np
root=Path(__file__).resolve().parents[1]
out=root.parent/'Receipts';out.mkdir(exist_ok=True)
assert (out/'archive.json').exists() and (root/'SHA256SUMS.txt').exists()
env=os.environ.copy();env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',NUMBA_CACHE_DIR=str(root/'Scratch/numba'),OPENBLAS_NUM_THREADS='1',LAB_TEST_LABEL='Recheck48')
def sha(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(label,*args):
 start=time.perf_counter()
 cmd=[sys.executable,'-B',*args]if label!='Blender'else list(args)
 with (out/(label+'.txt')).open('wb')as f:
  result=subprocess.run(cmd,env=env,cwd=root,stdout=f,stderr=subprocess.STDOUT)
 print(label,result.returncode,round(time.perf_counter()-start,2),flush=True)
 assert result.returncode==0,label
def rebuild():
 keys=['SolverOutput/seat-'+n+'.gz' for n in ['caps','pose','collision']]+['Anatomy/Delta/seat.npz']
 store={n:sha(root/n)for n in keys}
 run('Bake','Engine/bake48.py','seat','--body','--trace')
 checks={n:sha(root/n)==v for n,v in store.items()}
 run('Independent','Quality/check.py','seat','--dest',str(root/'Scratch/Fresh'),'--force')
 for label in ('Layers','Auto'):
  a=np.load(root/('Quality/Final/'+label+'/seat.npz'));b=np.load(root/('Scratch/Fresh/'+label+'/seat.npz'))
  assert set(a.files)==set(b.files)
  if label=='Layers':assert a['visibility'].shape==(125,33,8,4)
  for k in a.files:checks[label+'/'+k]=bool(np.array_equal(a[k],b[k]))
 (out/'solver.json').write_text(json.dumps(checks,indent=1),'utf8')
 assert all(checks.values()),checks
def web():
 run('Mirrors','WebDev/verify48.py')
 run('Compare','Release/check_compare.py')
 run('Browser','WebDev/test.py','body','filebody','lab','filelab','index','fileindex','mascot','filemascot')
def editions():
 run('Blender',sys.argv[1],'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P','Studio/verify48.py','--','short')
if __name__=='__main__':
 run('Freeze','Release/freeze.py')
 with cf.ThreadPoolExecutor(4)as pool:
  tasks=[pool.submit(fn)for fn in (rebuild,web,editions)]+[pool.submit(run,'Films','Show/verify48.py')]
  for t in tasks:t.result()
 print('reopened and recomputed',flush=True)
