"""Same scale, neutral studio and fixed camera for both gestures."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/render.py').read_text('utf8'))
folder='Temp/compare'
(base/folder).mkdir(exist_ok=True)
for frame in (range(70,115) if tag=='L1' else range(180,266)):
 s.frame_set(frame);update()
 shoot(tag+'-%03d'%frame,0,1.25,(-.079,-.039,1.205),560,672,2,5,folder)
