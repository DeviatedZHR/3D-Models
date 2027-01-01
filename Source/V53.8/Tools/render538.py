from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from ctx538 import *
from studio535 import engine,shot
dst=O8
detail=[
(171,40,(0,-89,1251),406,(844,678)),(171,0,(0,-78,1255),395,(824,650)),(171,90,(0,-48,1250),457,(814,678)),
(171,323,(0,-70,1252),423,(824,696)),(171,24,(0,-69,1280),454,(824,660),-25),
(37,20,(0,-40,1320),591,(806,744)),(130,325,(0,-55,1305),655,(846,735)),
(140,38,(0,0,842),1780,(694,930)),(150,-49,(0,-65,825),1640,(708,946)),
(160,54,(0,-111,729),1630,(848,920)),(163,-47,(0,-109,710),1610,(824,916)),
(171,36,(0,-67,1255),454,(842,706)),(171,90,(0,-41,1250),471,(820,678)),(171,0,(0,-80,1255),450,(820,678))]
detail.extend([
(160,68,(0,-214,553),432,(760,550)),(160,90,(0,-183,548),432,(800,620)),(150,58,(0,-115,535),514,(805,630)),(163,58,(0,-219,543),496,(808,620)),
(37,39,(0,-60,1270),770,(848,654)),(130,-36,(0,-115,1235),789,(858,713)),(140,42,(0,-37,805),840,(866,745)),
(171,61,(0,-74,1246),405,(800,690)),(171,28,(0,-82,1246),423,(866,704))])
def render(sc,label,requested,check=False):
 sc.render.image_settings.file_format='WEBP'
 for j in requested:
  if j>=100:
   a=j-100;shot(sc,dst/(label+'-w'+str(a)+'.webp'),171,a,(0,-10,854),1810,(686,1152),8)
   continue
  f,a,c,l,r,*other=detail[j];toggle=[]
  if 11<=j<=13:
   keep=set((k.head+' 0972 0973 Dress 0959 0960 0961 0962 0963 0964').split())
   for o in sc.objects:
    if o.type=='MESH' and not o.hide_render and not o.get('surface53') and o.get('id524',o.get('id523',''))not in keep:
     o.hide_render=True;toggle.append(o)
  shot(sc,(T7 if check else dst)/(label+'-d'+str(j)+'.webp'),f,a,c,l,r,6 if check else 10,other[0]if other else 0)
  for o in toggle:o.hide_render=False
 sc.render.use_persistent_data=False
if __name__=='__main__':
 opts=sys.argv[sys.argv.index('--')+1:]
 if 'check' in opts:
  for n in ['V0','V1','V2','V3']:
   sc,oo=start();engine()
   if n!='V0':dress(sc,oo,n)
   render(sc,n,[0,11],True)
 else:
  path=p8;bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);engine()
  for n in opts:
   sc=next(s for s in B.scenes if s.get('trial')==n)
   render(sc,n,[0,14,21,15,12,2,22,1,3,4,11,13,16,17,18,19,20,5,6,7,8,9,10]+[100+a for a in range(0,360,45)])
