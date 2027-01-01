"""High-resolution camera views for shape and seam review."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
s.frame_set(first);update();exec(tool('render'));s.frame_set(354);update();exec(tool('studio'))
cam.parent=None
for marker in s.timeline_markers:
 if marker.camera:marker.camera=None
s.camera=cam
exec(tool('camera'))
shots=[(3797,'转身',-7,1.865,0.842,5.),(3883,'下蹲',27,1.715,.644,6.4),(4199,'深蹲侧面',72,1.795,.66,6.4),(3968,'双臂过头',-17,1.652,1.16,2.7),(4298,'右臂高举',23,1.71,1.133,4.5)]
for f,label,ang,scale,height,el in shots:
 if [k for k in args[3:] if k.isdigit()] and str(f)not in args[3:]:continue
 s.frame_set(f);update();update_footlights()
 u,b,z=frame(f)[2]
 if f in [3883,4199]:b=.045
 shoot('基石少女-V58-'+label,ang,scale,(u,b,height),990,1320,el,12,'Review')
