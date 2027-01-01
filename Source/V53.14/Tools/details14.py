from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
views=[
 (171,90,0,406,'站立右侧','inner'),(171,43,1,392,'斜前裁片','inner'),(171,-90,0,400,'站立左侧','inner'),(171,164,2,435,'后领','inner'),(37,81,0,410,'举臂侧面','inner'),(37,-126,5,415,'举臂斜后','inner'),(130,-90,0,459,'交臂','inner'),(160,90,0,432,'坐稳','inner'),(171,30,0,490,'外衣前片','full'),(37,42,4,516,'举臂袖窿','full'),(130,28,0,540,'交臂肩袖','full'),(171,-52,0,504,'灰模 · 斜前','gray'),(171,90,0,455,'灰模 · 正侧','gray'),(37,60,9,440,'灰模 · 举臂','gray'),(171,7,-8,417,'灰模 · 正面','gray')]
if __name__=='__main__':
 from b14 import *
 from studio535 import engine,shot
 for tag in ['B1','A1']:
  sc,o,src=get14(tag,False)
  engine();sc.render.image_settings.file_format='WEBP'
  raw=[a for a in sc.objects if a.type=='MESH' and not a.hide_render]
  active=[a for a in raw if a in [o['Dress'],o['0972']] or a.get('binding13')]
  print('solo',tag,[a.name for a in active],flush=True)
  gray14=mat(tag+' · 统一白模',(.52,.56,.63))
  for j,(f,a,e,length,name,mode) in enumerate(views):
   out=review/(tag+'-'+str(j)+'.webp')
   if out.exists() and tag=='A1':continue
   for ob in raw:
    ob.hide_render=(mode=='inner' and ob not in active)
    if mode=='gray':
     for slot in ob.material_slots:slot.link='OBJECT';slot.material=gray14
   activate(sc,171);dg=C.evaluated_depsgraph_get();x,y,z=geom(o['0972'],dg)[0].T;mask=(z>=1175)&(z<=1366)&(abs(x)<109)
   activate(sc,f);dg=C.evaluated_depsgraph_get()
   pts=geom(o['0972'],dg)[0][mask]
   ctr=(pts.max(0)+pts.min(0))/2
   if j in [5,9]:ctr+=np.array([-23,25,7] if j==5 else [24,-21,0])
   print('render',tag,j,flush=True)
   shot(sc,out,f,a,tuple(ctr),length,(824,712),9,e)
  sc.render.use_persistent_data=False
