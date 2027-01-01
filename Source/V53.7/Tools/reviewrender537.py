from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from case537 import *
from studio535 import engine,shot
dst=R7/'Review'
detail=[
(171,40,(0,-89,1251),406,(844,678)),(171,0,(0,-78,1255),395,(824,650)),(171,90,(0,-48,1250),457,(814,678)),
(171,323,(0,-70,1252),423,(824,696)),(171,24,(0,-69,1280),454,(824,660),-25),
(37,20,(0,-40,1320),591,(806,744)),(130,325,(0,-55,1305),655,(846,735)),
(140,38,(0,0,842),1780,(694,930)),(150,-49,(0,-65,825),1640,(708,946)),
(160,54,(0,-111,729),1630,(848,920)),(163,-47,(0,-109,710),1610,(824,916)),
(171,36,(0,-67,1255),454,(842,706)),(171,90,(0,-41,1250),471,(820,678)),(171,0,(0,-80,1255),450,(820,678))]
def render(sc,label,requested,check=False):
 sc.render.image_settings.file_format='WEBP'
 for j in requested:
  if j>=100:
   a=j-100;shot(sc,dst/(label+'-w'+str(a)+'.webp'),171,a,(0,-10,854),1810,(686,1152),8)
   continue
  f,a,c,l,r,*other=detail[j];toggle=[]
  if j>=11:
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
  path=next((R7/'Blender').glob('*.blend'));bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);engine()
  for n in opts:
   sc=next(s for s in B.scenes if s.get('trial')==n)
   render(sc,n,([5,6,7,8,9,10] if n[0]=='K' else list(range(len(detail)))+([100+a for a in range(0,360,45)] if n!='V0' else [])))

