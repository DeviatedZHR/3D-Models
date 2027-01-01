from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from renders541 import prep
tag=sys.argv[-1];s,o=load541(tag,out);prep(s)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB'
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
for n in range(9):
 shot(s,ROOT541/'Temp'/f'{tag}_pan{n}.png',171,0,(n*240/512/8,-95,1094),240,(512,380),36,0)
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB'
 B.images['Render Result'].save_render(str(ROOT541/'Temp'/f'{tag}_pan{n}.png'),scene=s)
s.render.use_persistent_data=False
