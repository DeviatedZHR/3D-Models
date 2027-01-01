from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from renders541 import *
import roll541
s,o=load541('B1',out);roll541.apply(s,o);C.view_layer.update()
prep(s);s.render.image_settings.file_format='PNG';s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
for k in ('opening','opening2','front'):
 f,a,c,l,h=views[k]
 shot(s,ROOT541/f'Temp/roll{sys.argv[-1]}{k}.png',f,a,c,l,(780,580),6,h)
