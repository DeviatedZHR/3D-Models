"""Run from a fresh copy of the archive. Read source B/C from ../v385. Rebuild into a NEW sandbox directory."""
from pathlib import Path
import os,sys,subprocess as sp,shutil,json,argparse
parser=argparse.ArgumentParser()
parser.add_argument('--blender',default=shutil.which('blender'))
parser.add_argument('--out',type=Path,required=True)
parser.add_argument('--audit',action='store_true')
parser.add_argument('--film',action='store_true')
parser.add_argument('--simulate',action='store_true',help='Recompute the V39 offline cache and D contact cages')
parser.add_argument('--cpu',action='store_true',help='Avoid CUDA for the review renders')
opts=parser.parse_args()
if not opts.blender:raise SystemExit('Give --blender with the absolute Blender 5.3.1 executable path.')
src=Path(__file__).resolve().parent;out=opts.out.resolve()
if out.exists() or out.is_relative_to(src):raise SystemExit('Provide a new directory, outside the source tree.')
out.mkdir(parents=True);v=out/'_work/v395';b=v.parent/'v385';b.mkdir(parents=True)
shutil.copytree(src,v,ignore=shutil.ignore_patterns('*.blend','*.mp4','*.log','views','detail','__pycache__','cards','motion.npz','field.npz','probecloth.npz','dry.npz','*.png','*.jpg','*.csv'))
for n in ('B.blend','studio2.blend'):shutil.copy2(src.parent/'v385'/n,b/n)
os.environ.update(OPENBLAS_NUM_THREADS='3',OMP_NUM_THREADS='3',PYTHONUTF8='1')
def cmd(items):
 print(' '.join(map(str,items)),flush=True);sp.run(list(map(str,items)),cwd=v,check=True)
def blender(m,*a):
 cmd([opts.blender,'-b','--factory-startup','--offline-mode','--disable-autoexec','--python-exit-code','1','-t','8','-P',v/(m+'.py'),'--',*a])
def py(m,*a):cmd([sys.executable,v/(m+'.py'),*a])
blender('assemble')
if opts.simulate:
 blender('sample','sample');py('solver');py('clearance')
blender('build','live','solve' if opts.simulate else 'cached')
blender('hand/satin','live','produce')
if opts.simulate:
 blender('samplecloth','live','field','all')
 py('pressure','field','response2');py('side')
 # The first collision sweep uses a smaller mode budget and the initial liner setup.
 if (v/'original-pressure.py').exists():py('original-pressure','field','responses')
 blender('install','satin','final','responses')
 blender('elbow','final')
blender('master','satin','D','response2')
blender('refine','D','D2');blender('finish','full')
if opts.audit:
 for tag,source in [('B','../v385/B'),('C','../v385/studio2'),('A','approved')]:blender('audit',tag,source)
 py('metrics');blender('hand/auditA','all')
if opts.film:
 if opts.cpu:(v/'gpu.py').write_text('DEVICE="CPU"','utf8')
 cmd(['powershell.exe','-NoProfile','-NonInteractive','-File',v/'cards.ps1'])
 for t,file in [('B','../v385/B'),('C','../v385/studio2'),('D','approved')]:
  blender('render',t,file,'701','1276')
  blender('detail',t,file,'FSQX')
 for name,origin in [('Fix','D'),('Calign','C')]:
  (v/'views'/name).mkdir(exist_ok=True)
  for path in (v/'views'/origin).glob('*.png'):shutil.copyfile(path,v/'views'/name/path.name)
 blender('edit','576');py('verify_frames');py('framecheck')
print('Created',v/'approved.blend')
