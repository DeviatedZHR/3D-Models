from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from start529 import *
stamp=args[0]
load(ROOT/('Blender/V52.9-基石少女.blend' if stamp=='final'else 'Temp/'+stamp+'.blend'))
ss={s['trial']:s for s in B.scenes}
dest=ROOT/('Review' if stamp=='final' or 'out'in args else 'Temp/'+stamp+'_views');dest.mkdir(exist_ok=True)
pref=C.preferences.addons['cycles'].preferences
pref.compute_device_type='CUDA' if 'cuda'in args else 'OPTIX';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type==pref.compute_device_type
print('GPU',[(d.name,d.type,d.use)for d in pref.devices],flush=True)
local.update({'neck':(0,3,0,-60,1310,468),'right':(35,1,-125,-50,1342,346),'near':(90,0,0,-103,1275,372),'rear':(157,2,0,10,1310,520),'side2':(-90,0,0,-103,1275,372),'chest':(0,0,0,-80,1295,473),'arms':(35,0,0,-15,1390,1006),'frontfull':(0,0,0,0,940,2050),'oblique':(-46,0,0,0,940,2050),'profile':(90,0,0,0,940,2050),'back':(180,0,0,0,940,2050),'armfront':(0,1,0,-18,1330,900)})
def paint(k,f,view,fast=False):
 sc=ss[k];j='C'if k=='C3+D3'else k
 sfx='-m' if fast else '';file=dest/f'{j}-{f:03d}-{view}{sfx}.webp'
 if file.exists()and 'force'not in args:return
 if C.window.scene!=sc:C.window.scene=sc
 sc.frame_set(f);C.view_layer.update()
 if paint.last!=(k,view,fast):camera(sc,view);paint.last=(k,view,fast)
 sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE' if 'oidn'in args else 'OPTIX';sc.cycles.denoising_use_gpu='oidn'not in args
 sc.cycles.device='CPU' if 'cpu'in args else 'GPU';r=sc.render
 sc.cycles.samples=4 if fast else 10
 if fast:r.resolution_x,r.resolution_y=(560,536)if view in ('armfront','arms')else (440,600)
 elif view in ['right','neck','rear','chest','armfront','arms']:r.resolution_x,r.resolution_y=912,802
 elif view in ['frontfull','back','oblique','profile']:r.resolution_x,r.resolution_y=880,1200
 elif view in ['r45','l45','side','near','side2','front','tilt']:r.resolution_x,r.resolution_y=792,990
 if view in ['armfront','arms']:sc.camera.data.ortho_scale=1.185;sc.camera.location.z=1.395+8*math.sin(math.radians(local[view][1]))
 r.image_settings.quality=88 if fast else 97
 r.filepath=str(file);C.view_layer.update();t=time.time()
 print('PAINT',file.name,flush=True);bpy.ops.render.render(write_still=True,scene=sc.name)
 print('DONE',file.name,round(time.time()-t,3),flush=True)
paint.last=None
for k in ss:
 if 'e2'in args and k!='E2':continue
 if 'only'in args and k not in args:continue
 if 'test'in args:
  for f in [1,13,25,37,85,90]:paint(k,f,'frontfull',True)
  for f in [1,37]:paint(k,f,'arms')
 if 'more'in args:
  for v in ['arms','armfront']:paint(k,1,v)
 if 'stills'in args:
  for view in ['chest','near','r45','l45','side2','tilt','match','rear','frontfull','oblique','profile','back','macro']:paint(k,1,view)
  for f in [0,13,25,37,85]:
   for view in ['arms','oblique','armfront']:paint(k,f,view)
  for f in [1,13,25,37,85]:paint(k,f,'right')
  for f in [0,37]:
   for view in ['near','chest','rear']:paint(k,f,view)
 if 'movies'in args:
  for f in [*range(1,38),*range(74,110)]:paint(k,f,'frontfull',True)
 if 'shoulders'in args and k in ('C3+D3','E2'):
  for f in [*range(1,38,2),*range(75,110,2)]:paint(k,f,'arms',True)

