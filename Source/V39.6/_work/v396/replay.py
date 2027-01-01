"""Run in a NEWLY EXTRACTED archive, never on the working originals."""
import os,sys,subprocess as sp,shutil,json
from pathlib import Path
p=Path(__file__).resolve().parent
if not (p.parents[1]/'SHA256.json').exists():raise SystemExit('Run only in an independent extraction with SHA256.json.')
os.chdir(p)
os.environ.update(OPENBLAS_NUM_THREADS='2',OMP_NUM_THREADS='3',PYTHONUTF8='1')
names=json.loads((p/'names.json').read_text('utf8'))
exe=os.getenv('BLENDER_EXE')or shutil.which('blender')or r'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
def bl(script,*arg):sp.run([exe,'-b','--factory-startup','--offline-mode','--disable-autoexec','-t','6','--python-exit-code','1','-P',script+'.py','--',*map(str,arg)],check=True)
def run(script,*arg):sp.run([sys.executable,script+'.py',*map(str,arg)],check=True)
def ps(script):sp.run(['pwsh','-NoProfile','-File',script+'.ps1'],check=True)
op=sys.argv[1]if len(sys.argv)>1 else 'info'
source='../v395/approved'
if op in ('cached','xpbd'):
 if Path('body.blend').exists():raise SystemExit('Please extract to an empty directory first.')
 bl('pose',source,'body','controls.npz')
 if op=='xpbd':
  run('cloth','body.npz','cloth.npz');bl('guard','body','cloth','safe')
  bl('tight','body','safe','refine');bl('neck')
 bl('apply','body','safe','candidate');bl('complete')
elif op in ('audit','images','film'):
 if not Path('final.blend').exists():shutil.copyfile(p.parents[1]/names[0],p/'final.blend')
 if op=='audit':
  for tag,src in [('D',source),('Final','final')]:bl('judge',tag,src)
  run('metrics')
 elif op=='images':
  for tag,src in [('D',source),('Final','final')]:bl('detail',tag,src,'FSQX')
  ps('plates')
 elif op=='film':
  for tag,src in [('D',source),('Final','final')]:bl('render',tag,src,701,1276)
  ps('cards');bl('compose','main');run('framecheck');run('speed')
  bl('isolate');run('raster');bl('compose','layers');run('page')
else:print('cached | xpbd | audit | images | film. Read README.md first.')
