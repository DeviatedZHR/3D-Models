from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
views={
 'wrist':(171,87,(310,-26,1009),131,8),
 'left':(171,-89,(-311,-28,1005),154,7),
 'opening':(171,39,(0,-30,1350),443,40),
 'opening2':(171,58,(-83,-55,1335),270,43),
 'shoulder':(171,-38,(0,-42,1329),420,40),
 'brooch':(171,20,(0,-145,1307),188,4),
 'ribbon':(171,9,(-6,-142,1219),305,2),
 'lapel':(171,29,(100,-73,1293),227,15),
 'weave':(171,24,(68,-84,1213),133,0),
 'weave2':(171,0,(12,-112,1034),106,0),
 'stitch':(171,42,(155,-29,1271),199,4),
 'raised':(37,37,(0,-21,1312),548,17),
 'wings':(171,155,(15,71,945),656,2),
 'front':(171,8,(0,-43,1225),581,0),
 'inner':(37,148,(69,26,1319),237,0),
 'back':(171,180,(0,10,1335),342,0),
 'halter':(171,0,(0,10,1335),342,0)}
def prep(s):
 engine();s.render.image_settings.file_format='WEBP';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False;s.render.engine='CYCLES'
 s.cycles.use_adaptive_sampling=False;s.cycles.seed=41;s.cycles.use_animated_seed=False
def render(s,o,tag,run):
 prep(s);folder=folderSeal;raw=[x for x in s.objects if x.type=='MESH' and not x.hide_render]
 def w(k):return folder/f'{tag}-{k}.webp'
 if 'details' in run or 'eight'in run:
  s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
  for j in range(0,360,45):
   if 'eight' not in run:break
   shot(s,w('v'+str(j)),171,j,(0,11,895),1860,(770,1200),10,0)
  if 'details'in run:
   for key,(f,a,c,l,h)in views.items():
    if 'first'in run and key not in ('opening','wrist','inner','weave'):continue
    if key in ('inner','back','halter'):
     for ob in raw:ob.hide_render=(ob not in (o['Dress'],o['0972']))
    else:
     for ob in raw:ob.hide_render=False
    shot(s,w(key),f,a,c,l,(1000,734),14,h)
   for ob in raw:ob.hide_render=False
 if 'film' in run:
  s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
  for f in [171,37,130,160]+[i for i in range(172)if i not in (171,37,130,160)]:
   sh=next((int(n[1:])for n in run if n in ['S0','S1','S2']),None)
   if sh!=None and f%3!=sh:continue
   if w(f'm{f}').exists() and not 'force' in run:continue
   shot(s,w(f'm{f}'),f,30,(0,20,961),2070,(432,660),4,3)
 s.render.use_persistent_data=False

from sealFinish import candidate,T,A
folderSeal=T/('render_'+hashlib.sha256(candidate.read_bytes()).hexdigest()[:8])
folderSeal.mkdir(exist_ok=True)
views.update({'look':(171,40,(13,-29,1324),404,62),'hair':(37,30,(0,0,1471),533,3),'hairside':(37,102,(0,0,1471),536,4),'tie':(171,58.6,(8.82,-148.25,1297.73),246,32),'bar':(171,-58,(-313,-33,1004),188,25),'hemlift':(37,104,(0,-3,919),505,0),'hemcross':(130,104,(0,-3,919),505,0)})
if 'old' in sys.argv or 'new' in sys.argv:
 s,o=load541('B1',out if 'old' in sys.argv else candidate);prep(s);s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1; tag='B1' if 'old' in sys.argv else 'S'
 for n in ['look','hair','hairside','tie','bar','hemlift','hemcross']:
  f,a,c,l,h=views[n];shot(s,folderSeal/f'{tag}-{n}.webp',f,a,c,l,(1000,734),14,h)
else:
 s,o=load541('B1',candidate);render(s,o,'S',sys.argv)
