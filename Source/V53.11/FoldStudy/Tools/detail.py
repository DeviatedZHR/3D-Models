from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foldbase import *
from studio535 import engine,shot
# frame, yaw, pitch, center, crop mm
details=[
(160,90,0,(0,5,663),902),(160,45,2,(0,2,680),915),(160,125,5,(0,85,684),865),(160,0,6,(0,0,672),837),
(150,74,0,(0,-55,712),980),(163,63,2,(0,-56,732),981),(140,-43,3,(0,-6,803),960),
(160,90,0,(0,-191,554),471),(160,-92,0,(0,-186,555),515),(150,90,0,(0,-170,561),570),
(171,-15,40,(0,-34,1332),563),(171,105,24,(0,-13,1344),581),(171,162,33,(0,-10,1332),616),
(37,-39,0,(0,-27,1307),644),(37,34,27,(0,-34,1314),672),(130,-25,20,(0,-56,1328),698),
(160,-15,40,(0,65,1024),670),(85,20,21,(0,-42,1332),743),(171,36,0,(0,-47,1257),623),
(160,86,0,(0,-5,696),1582),(160,37,2,(0,-7,705),1572),(150,53,0,(0,-7,812),1734),
(160,90,0,(0,0,637),843),(160,90,0,(0,-5,650),877),(160,47,0,(0,0,648),826),
(160,90,0,(0,92,686),585),(160,60,23,(0,60,672),620),(160,-85,6,(0,36,701),732),(160,100,4,(0,170,682),630),(160,173,10,(0,80,670),812),
(171,90,0,(0,23,950),865),(171,125,1,(0,20,950),878),(171,178,0,(0,25,940),898),(171,90,0,(0,0,841),1800)]
if __name__=='__main__':
 opts=sys.argv[sys.argv.index('--')+1:];tag=opts[0]
 sc,oo,src=trialF(tag,'source'in opts);engine()
 sc.render.image_settings.file_format='WEBP'
 picks=[int(x) for x in opts if x.isdigit()]
 for j in picks or [0,1,2,3,4,5,19,22,23,24,25,26,27,28,29,30,31,32,33]:
  file=reviewF/(tag+('-d'+str(j) if j<100 else '-w'+str((j-100)*45))+'.webp')
  if j>=100:
   shot(sc,file,171,(j-100)*45,(0,-10,854),1810,(686,1152),8);continue
  f,a,p,c,l=details[j];hide=[]
  if 22<=j<=27:
   keep=set((k.head+' 0972 0973 0959 0960 0961 0962 0963 0964 0965 0966').split())
   if j in [23,27]:keep.add('Dress')
   for o in sc.objects:
    if o.type=='MESH' and not o.hide_render and o.get('id524',o.get('id523','')) not in keep:
     o.hide_render=True;hide.append(o)
  shot(sc,file,f,a,c,l,(784,952) if 19<=j<=21 or j==33 else (920,716),11,p)
  for o in hide:o.hide_render=False
 sc.render.use_persistent_data=False
