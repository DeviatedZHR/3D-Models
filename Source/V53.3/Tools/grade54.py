"""Orthographic and reference cameras • same 3D lights • no post generation."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
from core533 import *
rr.load(D/args[0])
pref=C.preferences.addons['cycles'].preferences
pref.compute_device_type='CUDA' if 'cuda'in args else 'OPTIX';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type==pref.compute_device_type
print([(d.name,d.type,d.use)for d in pref.devices],flush=True)
out=D/'Review'/'Studio' if 'final'in args else U/'draft'
out.mkdir(exist_ok=True)
for sc in sorted(B.scenes,key=lambda s:s.name,reverse=True):
 k=sc['trial']
 if 'only' in args and k not in args:continue
 def shoot(f,label,angle=0,ctr=(0,0,880),scale=1870,res=(580,1040),samp=6,view='studio'):
  dest=out/(k+'-'+label+'.webp')
  if dest.exists()and'force'not in args:return
  t=time.time()
  rr.local['studio']=(angle,0,*ctr,scale)
  activate(sc,f);rr.camera(sc,view)
  sc.render.use_persistent_data=True
  sc.render.resolution_x,sc.render.resolution_y=res
  sc.render.image_settings.quality=100
  sc.cycles.device='GPU';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE' if 'cuda'in args else 'OPTIX';sc.cycles.denoising_use_gpu='cuda' not in args
  sc.render.filepath=str(dest);C.view_layer.update()
  print("start",dest.name,flush=True)
  bpy.ops.render.render(write_still=True,scene=sc.name)
  print('Render12',dest.name,round(time.time()-t,3),flush=True)

 assert k=='S1'
 for label,ctr,w in [('Fold',(8,0,944),68),('Sleeve',(202,0,1145),68),('White',(-57,0,958),18),('Blue',(224,0,1153),18),('Body',(0,0,1124),815)]:
  shoot(171,('M1' if 'M1'in args[0] else 'Base')+label,0,ctr=ctr,scale=w,res=(920,670))
