from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
args=sys.argv[sys.argv.index('--')+1:]
snap='draft' in args
path=D/'Temp/stage.blend' if snap else dst
openfile(path)
if not snap:assert read(D/'Audit/build.json')['sha256']==sha(dst)
for k in args[0].split(','):
 sc=B.scenes[names[k]];C.window.scene=sc;sc.frame_set(1)
 for a in args[1:]:
  if a in ('draft','skip','test','fast'):continue
  f=D/('Temp' if 'test' in args else 'Review')/(k+'-'+a+('.png' if 'test' in args else '.webp'))
  if 'skip' in args and f.exists():continue
  cam(sc,a,'fast' in args)
  sc.render.filepath=str(f)
  if 'test'in args:sc.render.image_settings.file_format='PNG'
  C.view_layer.update()
  assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=sc.name)
  print('DONE',k,a,flush=True)

