from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
from base535 import *
def engine():
 pref=C.preferences.addons['cycles'].preferences
 pref.compute_device_type='CUDA';pref.refresh_devices()
 for dev in pref.devices:dev.use=dev.type=='CUDA'
 print([(d.name,d.type,d.use)for d in pref.devices],flush=True)
def shot(sc,path,f=171,a=0,ctr=(0,-7,854),length=1810,res=(672,1152),samp=7,pitch=0):
 t=time.time()
 rr.local['studio535']=(a,pitch,*ctr,length)
 activate(sc,f);rr.camera(sc,'studio535')
 sc.render.use_persistent_data=True;sc.render.resolution_percentage=100
 sc.render.resolution_x,sc.render.resolution_y=res;sc.render.image_settings.quality=97
 sc.cycles.device='GPU';sc.cycles.samples=samp;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_use_gpu=True
 sc.render.filepath=str(path);C.view_layer.update()
 bpy.ops.render.render(write_still=True,scene=sc.name)
 print('shot',path.name,round(time.time()-t,2),flush=True)
if __name__=='__main__':
 from build535 import start
 sc,s1,obs=start()
 engine()
 for si,ang,f in [(sc,0,171),(sc,45,171),(sc,0,37),(sc,0,130)]:
  shot(si,U5/('std'+si['trial']+'-'+str(ang)+'-'+str(f)+'.webp'),f,ang,ctr=(0,-12,925 if f==37 else 853),length=1930 if f==37 else 1810,res=(595,986),samp=5)
