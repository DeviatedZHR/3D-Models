"""Run on the fresh extraction. Detailed logs are kept outside of the packaged V47 tree."""
import subprocess,sys,os,shutil,hashlib,time,json,concurrent.futures
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1];dest=root.parent/'Receipts';dest.mkdir(exist_ok=True)
os.chdir(root)
assert (dest/'archive.json').is_file()
blender=sys.argv[1]
py=[sys.executable,'-B']
env=dict(os.environ,PYTHONUTF8='1',LAB_TEST_LABEL='Zip',NUMBA_CACHE_DIR=str(root/'Scratch'/'Numba'),OPENBLAS_NUM_THREADS='1')
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(key,cmd):
 print('BEGIN',key,flush=True);start=time.perf_counter()
 with (dest/(key+'.log')).open('wb')as o:
  subprocess.run(cmd,stdout=o,stderr=subprocess.STDOUT,check=True,cwd=root,env=env)
 print('PASS',key,round(time.perf_counter()-start,2),flush=True)
def packs():
 run('assets',py+['WebDev/verify_assets.py'])
 run('movie',py+['Show/verify.py'])
 run('compare',py+['Publish/check_compare.py'])
 run('site',py+['WebDev/test.py','body','filebody','lab','filelab','moves','filemoves','cross','filecross','index','fileindex','mascot','filemascot'])
 for f in (root/'WebDev').glob('*Zip.json'):shutil.copyfile(f,dest/f.name)
 assert len(list(dest.glob('*Zip.json')))==12
def blender_test():
 run('blender',[blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P','Studio/verify47.py','--','short'])
def calc():
 tmp=root/'Scratch'/'checks'
 keys=['seat','pivot']
 run('independent',py+['Validation/rig.py','Auto',*keys,'--out',str(tmp),'--workers','4'])
 run('layers',py+['Validation/layers.py',*keys,'--out',str(tmp),'--workers','4'])
 result={}
 for k in keys:
  for layer in ['Auto','Layers']:
   f=layer+'/'+k+'.npz'
   with np.load(tmp/f) as a,np.load(root/'Validation/Results'/f)as b:
    assert set(a.files)==set(b.files)
    result[f]={key:bool(np.array_equal(a[key],b[key],equal_nan=True)if a[key].dtype.kind=='f'else np.array_equal(a[key],b[key])) for key in a.files if key!='source'}
    assert all(result[f].values()),(f,result[f])
 (dest/'recomputed.json').write_text(json.dumps(result,indent=1))
def solver():
 files=['Anatomy/Delta/seat.npz']+['Site/assets/lab/seat-'+x+'.gz'for x in ['pose','collision','caps']]
 hashes={k:digest(Path(k))for k in files}
 old=dict(np.load(files[0]))
 run('skin',py+['Anatomy/drive.py','seat'])
 with np.load(files[0])as check:assert all(np.array_equal(check[k],v)for k,v in old.items())
 run('solve',py+['Engine/solve47.py','seat'])
 report={k:[hashes[k],digest(Path(k))]for k in files}
 (dest/'rebaked.json').write_text(json.dumps(report,indent=1))
 assert all(a==b for k,(a,b)in report.items()if k.endswith('.gz'))
def test():
 assert all(digest(root/k)==v for k,v in json.loads((root/'Anatomy/locked.json').read_bytes())['sha256'].items())
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  jobs=[pool.submit(f)for f in [packs,blender_test,calc]]
  for j in jobs:j.result()
 solver()
 print('ALL PASS',flush=True)
if __name__=='__main__':
 if len(sys.argv)>2:globals()[sys.argv[2]]()
 else:test()
