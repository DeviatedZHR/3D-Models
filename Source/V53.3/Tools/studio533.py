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
  sc.render.image_settings.quality=97
  sc.cycles.device='GPU';sc.cycles.samples=6 if samp>=10 else 4;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE' if 'cuda'in args else 'OPTIX';sc.cycles.denoising_use_gpu='cuda' not in args
  sc.render.filepath=str(dest);C.view_layer.update()
  print("start",dest.name,flush=True)
  bpy.ops.render.render(write_still=True,scene=sc.name)
  print('Render12',dest.name,round(time.time()-t,3),flush=True)

 if 'sample' in args:
  shoot(171,'necktest',0,ctr=(0,-67,1319),scale=379,res=(920,760),samp=11)
  continue
 if 'head' in args:
  for a in [0,45]:shoot(171,'trial'+str(a),a,ctr=(0,-5,1440),scale=640,res=(660,670),samp=8)
  continue
 for a in range(0,360,45):shoot(171,'natural'+str(a),a,res=(650,1120),samp=7)
 for a in [0,45,90,180]:shoot(171,'sleeve171_'+str(a),a,ctr=(0,-10,1210),scale=690,res=(1110,890),samp=10)
 if True:
  for f in [173]:
   for a in [0,45,90]:shoot(f,'H'+str(f-171)+'_'+str(a),a,ctr=(0,-5,1460),scale=640,res=(820,850),samp=8)

 for idx,a,ctr,scale in [(0,0,(0,0,1220),654),(1,0,(0,-67,1319),379),(2,-17,(-205,-10,1153),530),(3,12,(0,-18,947),674),(4,155,(0,0,1010),745)]:
  shoot(171,'cut'+str(idx),a,ctr=ctr,scale=scale,res=(920,760),samp=11)
