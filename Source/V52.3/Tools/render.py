from pathlib import Path
import sys,time
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
args=sys.argv[sys.argv.index('--')+1:]
stamp=args[0];test='test'in args
if stamp!='live':openfile(dst if stamp=='final' else D/'Temp'/(stamp+'.blend'))
def render(k,a):
 sc=B.scenes[names[k]];C.window.scene=sc;sc.frame_set(1)
 f=D/('Temp' if test else 'Review')/(k+'-'+a+('.png' if test else '.webp'))
 if 'skip'in args and f.exists():return
 cam(sc,a,'fast'in args)
 sc.render.filepath=str(f)
 if test:sc.render.image_settings.file_format='PNG'
 if 'lite'in args:sc.cycles.samples=4 if a in specials else 3
 C.view_layer.update()
 t=time.time()
 assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=sc.name)
 print('DONE',k,a,round(time.time()-t,2),flush=True)
for entry in args[1:]:
 if ':'not in entry:continue
 ks,views=entry.split(':')
 for k in ks.split(','):
  for a in views.split(','):
   render(k,a)
