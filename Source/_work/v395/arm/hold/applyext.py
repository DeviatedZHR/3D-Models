from pathlib import Path
import os,time,hashlib,subprocess,sys
p=Path(__file__).resolve().parent
v=p.parents[1]
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
for name in ['turnleft','sit32','rise32','wavefull']:
 fp='arm/hold/sample_'+name
 started=time.monotonic()
 while 'SAMPLED '+name not in (p/'extras.log').read_text('utf8',errors='ignore') and not (v/(fp+'.npz')).exists():
  if time.monotonic()-started>600:raise RuntimeError('sample timed out')
  time.sleep(1.)
 time.sleep(1.5)
 print('Pressure',name,flush=True)
 subprocess.run([sys.executable,str(v/'pressure.py'),fp,'arm/hold/cage_'+name],check=True)
