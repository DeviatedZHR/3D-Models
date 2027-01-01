"""Render the full keyed range directly with Cycles persistent data."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from start529 import *
load(ROOT/'Blender/V52.9-基石少女.blend')
ss={s['trial']:s for s in B.scenes}
pref=C.preferences.addons['cycles'].preferences
pref.compute_device_type='CUDA' if 'cuda'in args else 'OPTIX';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type==pref.compute_device_type
local.update({'frontfull':(0,0,0,0,940,2050),'arms':(35,0,0,-15,1395,1185)})
for k in ['E2','E1','E3','C3+D3']:
 if k not in args:continue
 sc=ss[k];C.window.scene=sc
 for view in ['frontfull','arms']:
  if view=='arms'and ('arm'not in args or k not in ('E2','C3+D3')):continue
  if view=='frontfull' and 'noFront'in args:continue
  camera(sc,view)
  if 'test'in args:sc.frame_end=6
  sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE' if 'cuda'in args else 'OPTIX';sc.cycles.denoising_use_gpu='cuda'not in args
  sc.cycles.device='GPU';sc.cycles.samples=5 if 'cuda' not in args else 3
  r=sc.render;r.resolution_x,r.resolution_y=(560,536) if view=='arms' else(440,600)
  j='C'if k=='C3+D3'else k
  r.image_settings.quality=90;r.use_overwrite=False
  target=ROOT/('Temp' if 'test'in args else 'Review')/'Motion';target.mkdir(exist_ok=True)
  r.filepath=str(target/(j+'-'+view+'-###'))
  t=time.time()
  print('render',k,view,flush=True)
  bpy.ops.render.render(animation=True,scene=sc.name)
  print('sequence',k,view,time.time()-t,flush=True)
