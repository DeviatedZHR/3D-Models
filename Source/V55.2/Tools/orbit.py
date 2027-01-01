"""A single uncut camera orbit. Source movements untouched. Run with -- R1 100 read."""
from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('record={}')[0])
from math import sin,cos,pi
d=base/'Temp'/'orbit';d.mkdir(exist_ok=True)
def ease(a,b,x):
 v=max(0,min(1.,(x-a)/(b-a)));return v*v*(3.-2.*v)
def pulse(a,b,c,d,x):return ease(a,b,x)-ease(c,d,x)
r.resolution_x=800;r.resolution_y=960;c.samples=8;r.image_settings.compression=12
r.use_compositing=True;assert s.compositing_node_group and s.frame_current==171
events=[]
N=168
for idx in range(N):
 dst=d/('R1-%03d.png'%idx)
 x=idx/N;phase=x*2*pi
 # Slow past the eyes and over the nape; maintain the framing of both outlying curls.
 az=phase-.454*sin(phase)-.129*sin(2*phase)
 el=radians(3.2+2.7*(1-cos(az))+1.3*sin(az*2))
 scale=.442+.030*sin(az)**2+.024*(.5+.5*cos(az))
 center=Vector((0.,.009-.009*cos(az),1.516-.014*cos(az)))
 dr=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 mx=(-dr).to_track_quat('-Z','Y').to_matrix().to_4x4();mx.translation=center+dr*2.80
 cam.matrix_world=mx;cam.data.ortho_scale=scale
 blink=pulse(.072,.09,.097,.122,x)+pulse(.835,.85,.859,.886,x)
 smile=pulse(.00,.129,.181,.24,x)+pulse(.785,.913,.94,1.,x)
 glance=.31*sin(az)*ease(-.1,.9,cos(az))
 face(blink,.12+.41*smile,.02+.136*smile,glance,.052*smile)
 s.frame_set(171);update()
 events.append(dict(i=idx,azimuth=math.degrees(az),elevation=math.degrees(el),scale=scale,blink=blink,smile=smile,look=glance))
 if not dst.exists():
  r.filepath=str(dst);bpy.ops.render.render(write_still=True,scene=s.name)
(base/'Audit/orbit.json').write_text(json.dumps(events,indent=1),'utf8')
