"""Recompute a fresh copy from source. Never overwrite the packaged Blender files."""
from pathlib import Path
import sys, tempfile, subprocess, shutil, argparse
p=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--blender', default='blender', help='Blender executable path')
ap.add_argument('--cached', action='store_true', help='Reuse the supplied simulation samples')
args=ap.parse_args()
root=Path(tempfile.mkdtemp(prefix='V39_run_',dir=p.parent))
print('Output directory',root,flush=True)
for n in 'sample.py wind.py solver.py hair.json clearance.py bake.py build.py intro.txt stress.py sk/sim.py trim/sim.py wing/sim.py base.blend sk/cache.json trim/dynamics.json wing/wing_diagnostics.json haircache.npz clearance.json guide.npz hairTrace.json gravity_check.json'.split():
 f=p/n
 if not f.is_file() or f.suffix not in {'.py','.json','.blend','.txt','.npz'}:continue
 d=root/f.relative_to(p)
 d.parent.mkdir(exist_ok=True,parents=True)
 shutil.copy2(f,d)
def run(cmd):
 print('Running',cmd,flush=True)
 subprocess.run(cmd,cwd=root,check=True)
def bl(script,*opts):
 run([args.blender,'-b','--factory-startup','--offline-mode','--disable-autoexec','--python-exit-code','1','-t','6','-P',str(root/script),'--',*opts])
if not args.cached:
 bl('sample.py','sample')
 for file in ['solver.py','clearance.py']:
  run([sys.executable,str(root/file)])
bl('build.py','result',*(() if args.cached else ('solve',)))
dest=root/'result.blend'
assert dest.is_file(),dest
print('Finished',dest)
