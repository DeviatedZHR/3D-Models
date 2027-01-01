"""R1 motion tests on the final S1 model. Use the actor's original timing and the same studio."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
s.frame_set(first);update();exec(tool('render'))
s.frame_set(354);update();exec(tool('studio'))
cam.parent=None
for mark in s.timeline_markers:
 if mark.camera:mark.camera=None
s.camera=cam
r.image_settings.compression=14
folder='Temp/film' if detail>=60 else 'Temp/proof'
frames=list(range(12,65))+list(range(115,142))+list(range(366,430))
assert len(frames)==144
events=[]
framing='widen' in args
partial='slice' in args
if partial:
 k=args.index('slice')
 lo,hi=map(int,args[k+1:k+3])
for i,f in enumerate(frames):
 if detail<60 and i not in [0,24,52,53,67,79,81,114,134,143]:continue
 s.frame_set(f);update();update_footlights()
 p=carrier.matrix_world.translation
 if i<53:
  t=i/52.
  a=11.+23.*smooth(t);scale=1.598-.102*math.sin(t*math.pi)
  center=(0.,.02,1.253+.067*math.sin(t*math.pi));el=4.
  # Leave room for fingertips at full reach, then move in when the arms converge.
  w=smooth((21-i)/15.)+.77*smooth((i-31)/16.)
  scale+=.694*w
  center=(0.,.02,center[2]-.362*w)
 elif i<80:
  t=(i-53)/26.
  a=-22.+13.*t;scale=1.413
  center=(0.,-.026,1.195);el=5.5
 else:
  t=(i-80)/63.
  a=54.-26.*smooth(t);scale=1.643-.215*smooth(t)
  center=(p.x,p.y-.027,1.005+.081*smooth(t));el=5.
 shot='H-%03d'%i
 render=(not framing or (i<53 and w>0.))
 if partial:render=lo<=i<hi and not(i<53 and w>0.)
 if render:
  shoot(shot,a,scale,center,9*detail,12*detail,el,6 if detail>=60 else 4,'Temp/wide' if framing else folder)
 events.append([i,f,a,scale,center,el])
(base/'Audit'/(('history-part-'+str(lo)+'-' if partial else ('history-wide-' if framing else 'history-camera-'))+str(detail)+'.json')).write_text(json.dumps(dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),frames=events),indent=1),'utf8')
