import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from skin13base import *
from studio535 import rr
def shot(sc,path,f=171,a=0,ctr=(0,-7,854),length=1810,res=(672,1152),samp=7,pitch=0):
 t=time.time()
 rr.local['studio535']=(a,pitch,*ctr,length)
 activate(sc,f);rr.camera(sc,'studio535')
 sc.render.use_persistent_data=True;sc.render.resolution_percentage=100
 sc.render.resolution_x,sc.render.resolution_y=res;sc.render.image_settings.quality=97
 sc.cycles.device='CPU';sc.cycles.samples=samp;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_use_gpu=False
 sc.render.filepath=str(path);C.view_layer.update()
 bpy.ops.render.render(write_still=True,scene=sc.name)
 print('shot',path.name,round(time.time()-t,2),flush=True)

import skin13
sc,oo,src=get12('Z1')
sc.render.image_settings.file_format='WEBP'
for o in sc.objects:
 if o.type=='MESH' and not o.hide_render and o not in [oo['0972'],oo['Dress']]:o.hide_render=True
for tag in ['A1']:
 if tag=='A1':ob=skin13.apply(sc,oo,src)
 for j,(f,a,e,length) in enumerate([(171,90,0,425),(37,90,0,387),(130,-90,0,446),(160,90,0,447),(37,-125,4,320),(37,55,0,330),(171,-90,0,435)]):
  if j==0:continue
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  mask=(z>=1190)&(z<=1366);pts=geom(oo['Dress'],dg)[0][mask]
  ctr=(pts.max(0)+pts.min(0))/2
  if j==4:ctr=ctr+np.array([-32,43,8])
  if j==5:ctr=ctr+np.array([52,-39,0])
  shot(sc,O/('skin13final'+tag+'-'+str(j)+'.webp'),f,a,tuple(ctr),length,(824,712),8,e)
 sc.render.use_persistent_data=False
