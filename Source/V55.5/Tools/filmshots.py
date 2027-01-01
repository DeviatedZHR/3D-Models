from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
def load(n):return (base/'Tools'/(n+'.py')).read_text('utf8')
exec(load('render'));exec(load('studio'))
import numpy as np
assert mode=='read'
cam.parent=None
exec(load('dolly'))
r.image_settings.compression=14
events=[]
folder='Temp/film' if detail==100 else 'Temp/proof'
(base/folder).mkdir(exist_ok=True)
frames=range(172) if detail==100 else [0,16,22,30,34,39,47,51,57,63,70,78,94,104,114,131,148,171]
for i in ([int(q)for q in args[3:]] if args[3:] else frames):
 s.frame_set(360+i);update();update_footlights()
 angle,scale,center,el=frame(i)
 shot=tag+'-%03d'%i
 shoot(shot,angle,scale,center,int(9*detail),int(12*detail),el,9 if detail==100 else 5,folder)
 events.append([i,360+i,angle,scale,center,el])
(base/'Audit'/('camera-'+tag+'-'+str(detail)+'.json')).write_text(json.dumps(events,indent=1),'utf8')
