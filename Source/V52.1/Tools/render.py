from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
args=sys.argv[sys.argv.index('--')+1:]
assert sha(dst)==read(D/'Audit/build.json')['sha256']
open_scene(dst)
gpu='gpu' in args
if gpu:
 pref=C.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
for k in args[0].split(','):
 sc=B.scenes[labels[k]];C.window.scene=sc;sc.frame_set(1)
 for a in args[1:]:
  if a in ('gpu','test','skip'):continue
  zoom=a[0]if a[0]in 'zs'else ''
  camera(sc,int(a[len(zoom):]),zoom)
  sc.cycles.device='GPU' if gpu else 'CPU'
  if 'test' in args:sc.cycles.samples=4
  file=D/('Temp' if 'test'in args else 'Review')/(k+'-'+a+('.png' if 'test'in args else '.webp'))
  if 'skip'in args and file.is_file():continue
  sc.render.filepath=str(file)
  if 'test' in args:sc.render.image_settings.file_format='PNG'
  C.view_layer.update()
  assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=sc.name)
  print('DONE',k,a,flush=True)

