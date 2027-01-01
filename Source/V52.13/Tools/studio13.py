"""Orthographic and reference cameras • same 3D lights • no post generation."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
from core13 import *
rr.load(D/args[0])
pref=C.preferences.addons['cycles'].preferences
pref.compute_device_type='CUDA' if 'cuda'in args else 'OPTIX';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type==pref.compute_device_type
print([(d.name,d.type,d.use)for d in pref.devices],flush=True)
out=D/'Review'/'Studio' if 'final'in args else U/'draft'
out.mkdir(exist_ok=True)
for sc in B.scenes:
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
  sc.render.image_settings.quality=97
  sc.cycles.device='GPU';sc.cycles.samples=9 if samp>=10 else 5;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE' if 'cuda'in args else 'OPTIX';sc.cycles.denoising_use_gpu='cuda' not in args
  sc.render.filepath=str(dest);C.view_layer.update()
  print("start",dest.name,flush=True)
  bpy.ops.render.render(write_still=True,scene=sc.name)
  print('Render12',dest.name,round(time.time()-t,3),flush=True)
 if 'all' in args or 'medal'in args:
  for v in ['match','macro','crown','r90','r45']:
   shoot(1,'pin'+v,view=v,res=(1440,1140) if v=='match' else (1000,900) if v in ('macro','crown') else (850,990),samp=12)
 if 'all'in args or 'wear' in args:
  for a in range(0,360,45):shoot(1,'wear'+str(a),a,res=(650,1120),samp=7)
 if 'natural' in args and k=='U1':
  for a in range(0,360,45):shoot(171,'natural'+str(a),a,res=(650,1120),samp=7)
 if 'portrait'in args:
  for f in ([1,171] if k=='U1' else [1]):
   for a in [0,45,90,180]:shoot(f,'sleeve'+str(f)+'_'+str(a),a,ctr=(0,-10,1210),scale=690,res=(1110,890),samp=10)
 if 'all'in args or 'test' in args:
  for f in frames:
   a=0 if f not in (120,130,140,150,160) else {120:35,130:-30,140:63,150:65,160:70}[f]
   shoot(f,'pose'+str(f),a,ctr=(0,0,945),scale=2070,res=(790,940),samp=5)
 if 'hem'in args:
  for f in (140,150,160):
   for a in (155,65):shoot(f,f'hem{f}_{a}',a,ctr=(0,-85,{140:865,150:785,160:638}[f]),scale=700,res=(915,800),samp=10)
 if 'all'in args or 'detail'in args:
  for f in [1,13,37,85,130]:shoot(f,'detail'+str(f),35,ctr=(-115,-15,1360),scale=560,res=(800,775),samp=8)
