from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
views=[
 (171,90,0,406,'站立右侧','inner'),(171,43,1,392,'斜前裁片','inner'),(171,-90,0,400,'站立左侧','inner'),(171,164,2,435,'后领','inner'),(37,81,0,410,'举臂侧面','inner'),(37,-126,5,415,'举臂斜后','inner'),(130,-90,0,459,'交臂','inner'),(160,90,0,432,'坐稳','inner'),(171,30,0,490,'外衣前片','full'),(37,42,4,516,'举臂袖窿','full'),(130,28,0,540,'交臂肩袖','full'),(171,-52,0,504,'灰模 · 斜前','gray'),(171,90,0,455,'灰模 · 正侧','gray'),(37,60,9,440,'灰模 · 举臂','gray'),(171,7,-8,417,'灰模 · 正面','gray')]
views.extend([(171,75,0,520,'站姿 · 胸腹侧前','full'),(171,16,0,568,'胸腹与前腰','waist'),(37,10,-6,605,'举臂 · 正面','full'),(150,48,0,1750,'屈膝','seat'),(160,70,0,1440,'坐稳','seat'),(165,48,0,1760,'起身','seat'),(160,44,0,870,'坐姿 · 腰裙','lap'),(130,-36,6,641,'交臂侧前','full'),(37,145,0,590,'举臂 · 后肩','full'),(171,171,0,510,'灰模 · 后领与衣背','gray'),(171,25,0,620,'灰模 · 腰与扣饰','gray')])
if __name__=='__main__':
 from b16 import *
 from studio535 import engine,shot
 for tag in ['D1','C1']:
  sc,o,src=get16(tag,False)
  engine();sc.render.image_settings.file_format='WEBP'
  raw=[a for a in sc.objects if a.type=='MESH' and not a.hide_render]
  active=[a for a in raw if a in [o['Dress'],o['0972']] or a.get('binding13')]
  print('solo',tag,[a.name for a in active],flush=True)
  gray14=mat(tag+' · 统一白模',(.52,.56,.63))
  for j in [8,9,10,15,16,17,18,19,20,21,22,23,11,12,13,14,24,25,0,1,2,3,4,5,6,7]:
   f,a,e,length,name,mode=views[j]
   out=review/(tag+'-'+str(j)+'.webp')
   if out.exists():continue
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
   if mode=='waist' or j==25:ctr[2]-=94
   if mode=='seat':ctr=np.array([0,18,645 if f==160 else 770])
   if mode=='lap':ctr=np.array([0,12,727])
   shot(sc,out,f,a,tuple(ctr),length,(855,1032)if mode=='seat'else (906,784),9,e)
  sc.render.use_persistent_data=False
