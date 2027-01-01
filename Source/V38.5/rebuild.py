"""Create a fresh sibling directory and regenerate body transfer, physical solve and contact-corrected output. Does not write the master source."""
from pathlib import Path
import sys, os, subprocess, argparse, shutil, tempfile
p=Path(__file__).resolve().parent
cfg=argparse.ArgumentParser()
cfg.add_argument('--blender',required=True)
cfg.add_argument('--cached',action='store_true')
cfg.add_argument('--validate',action='store_true')
cfg.add_argument('--film',action='store_true')
opt=cfg.parse_args()
bl=Path(opt.blender).resolve();assert bl.is_file()
dst=Path(tempfile.mkdtemp(prefix="KS39-",dir=p.parent))
print('New build folder:',dst,flush=True)
for a in p.iterdir():
 if a.suffix in ('.py','.npz','.npy','.json','.md','.txt') or a.name=='source.blend':
  shutil.copy2(a,dst/a.name)
 elif a.name in ['sk','trim','wing','contact','clips','data','cards']:
  shutil.copytree(a,dst/a.name)
assert (dst/'source.blend').is_file()
os.environ.update(OPENBLAS_NUM_THREADS='3',OMP_NUM_THREADS='3',PYTHONUTF8='1')
def run(*a):subprocess.run(a,cwd=dst,check=True)
def blender(script,*arg):
 run(bl,'-b','--factory-startup','--offline-mode','--disable-autoexec','--python-exit-code','1','-t','6','-P',script+'.py','--',*arg)
def py(script):run(sys.executable,script+'.py')
if not opt.cached:
 py('library385');py('heel')
blender('compose')
if not opt.cached:
 blender('sample','sample');py('solver');py('clearance')
blender('build','live','cached' if opt.cached else 'solve')
blender('sole','cached' if opt.cached else 'compute')
if opt.validate:
 blender('verify','motion5');blender('shoecheck','studio2')
if opt.film:
 # Render the finished motion (no need to render pre-correction walking first).
 for tag,src in [('A','source'),('B','B'),('C','motion5')]:
  blender('finalcam',tag,src,'701','1276','1','batch')
 for target,base,start,stop in [('Afull','A',819,852),('Bfull','B',719,784),('Cpass','C',941,947),('Cpass','C',1092,1246)]:
  sub=dst/'views'/target;sub.mkdir(exist_ok=True)
  for t in range(start,stop+1):
   f='f%04d.png'%t;shutil.copy2(dst/'views'/base/f,sub/f)
 blender('edit','398')
print('Completed:',dst/'studio2.blend',dst/'motion5.blend',flush=True)