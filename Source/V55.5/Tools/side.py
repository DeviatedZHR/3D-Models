"""Fixed-angle walking inspection, no retiming."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
def load(n):return (base/'Tools'/(n+'.py')).read_text('utf8')
exec(load('render'));exec(load('studio'))
assert mode=='read'
cam.parent=None;r.image_settings.compression=14
folder='Temp/side';(base/folder).mkdir(exist_ok=True)
for i in (range(80) if len(args)==3 else [int(j)for j in args[3:]]):
 s.frame_set(360+i);update();update_footlights()
 shoot(tag+'-%03d'%i,78.,3.435,(0.,-.881,.831),1280,720,4.1,7,folder)
