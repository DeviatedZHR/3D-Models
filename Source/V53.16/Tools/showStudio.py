"""Eight orthographic views with original material slots. Blender background only."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'Tools'),str(R.parent/'V53.15/Tools')]
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0];assert tag in ('C1','D1')
if tag=='C1':
 from b16 import get16 as read_scene
else:
 from b16 import get16 as read_scene
from studio535 import engine,shot
sc,o,_=read_scene(tag,False)
engine()
sc.render.image_settings.file_format='WEBP'
sc.render.film_transparent=True
for a in range(0,360,45):
 path=R/'Review'/f'show{tag}-t{a}.webp'
 if path.is_file() and 'overwrite' not in args:continue
 shot(sc,path,171,a,(0,-10,845),1820,(780,1190),10,0)
sc.render.use_persistent_data=False
