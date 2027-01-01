"""Short matched, normally timed proof. Only rendered in memory, no animation added to the blend."""
from pathlib import Path
from math import sin,cos,pi
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('record={}')[0])
d=base/'Temp'/'motion';d.mkdir(exist_ok=True)
def smooth(a,b,x):
 z=max(0,min(1,(x-a)/(b-a)));return z*z*(3-2*z)
def shape(t,a,b,c,d):return smooth(a,b,t)-smooth(c,d,t)
c.samples=5;r.resolution_x=678;r.resolution_y=784
r.image_settings.file_format='PNG';c.max_bounces=2
events=[]
for idx in range(96):
 dest=d/(tag+'-%03d.png'%idx)
 t=idx/24
 # Original recorded body segment F073-109 at 24 fps, plus still lead-in and end.
 fr=min(109,73+max(0,idx-26))
 blink=shape(t,.49,.596,.638,.812)+shape(t,2.958,3.075,3.114,3.297)
 joy=shape(t,.64,1.58,2.36,3.48)
 glance=shape(t,.03,.45,1.47,2.54)-.53*shape(t,2.50,2.91,3.45,3.96)
 theta=-12+34*(.5-.5*cos(pi*t/4.))
 events.append((idx,fr,blink,joy,glance,theta))
 if dest.exists():continue
 s.frame_set(fr);face(blink,.44*joy,.31*joy,.28*glance,.075*glance)
 az=radians(theta);el=radians(2.6)
 dr=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 mx=(-dr).to_track_quat('-Z','Y').to_matrix().to_4x4()
 mx.translation=Vector((0,-.015,1.48))+dr*2.8
 cam.matrix_world=mx;cam.data.ortho_scale=.509
 r.filepath=str(dest);update();bpy.ops.render.render(write_still=True,scene=s.name)
 if idx%12==0:print('proof',tag,idx,fr,flush=True)
(base/'Audit'/('performance-'+tag+'.json')).write_text(json.dumps(events),'utf8')
