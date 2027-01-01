"""V40 production master only. Outputs are written into an independent fresh extraction."""
import hashlib,os,sys,json,subprocess as sp,shutil
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parents[2]
mode=sys.argv[1]if len(sys.argv)>1 else 'help'
if mode not in ('cached','solve','verify','pictures'):
 print('Use python rebuild.py cached | solve | verify | pictures in a new copy of the archive. See README.md.');raise SystemExit
os.chdir(p)
exe=os.getenv('BLENDER_EXE')or shutil.which('blender')or r'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
os.environ.update(PYTHONUTF8='1',OPENBLAS_NUM_THREADS='2',OMP_NUM_THREADS='3')
def bl(k,*args):sp.run([exe,'-b','--factory-startup','--offline-mode','--disable-autoexec','-t','4','--python-exit-code','1','-P',k+'.py','--',*map(str,args)],check=True)
def py(k,*args):sp.run([sys.executable,k+'.py',*args],check=True)
def sha(f):
 with f.open('rb')as reader:return hashlib.file_digest(reader,'sha256').hexdigest()
records=json.loads((p/'bundle.json').read_text('utf8'))
base=root/'基石少女-V39.6-分层接触.blend'
assert sha(base)==records['source'],'V39.6 E source mismatch'
if mode in ('cached','solve'):
 if (p/'master.blend').exists():raise SystemExit('Protected current master. Please use an empty extraction containing the scripts, the E file and pressure.npz only.')
 if mode=='solve':
  bl('collect','E',701,1276,'input')
  py('solve2');bl('settle','v2');bl('check','v3','guard');py('basis','v3')
 else:assert sha(p/'pressure.npz')==records['cache'],'pressure cache mismatch'
 bl('build')
else:
 if not(p/'master.blend').exists():shutil.copyfile(root/'基石少女-V40-制作母版.blend',p/'master.blend')
 if mode=='verify':
  for tag,src in [('E','../../../基石少女-V39.6-分层接触'),('F','master')]:
   bl('audit',tag,src)
   bl('judge',tag,src,750,844,915,928,1000,1058,1065,1079,1082,1085,1088,1130,1192,1225)
  py('stats')
 else:
  bl('detail','Entry','../../../基石少女-V39.6-分层接触','X','915,928,1058,1065,1085,1130,1225')
  bl('detail','Prep','master','X','915,928,1058,1065,1085,1130,1225')
  py('section')
