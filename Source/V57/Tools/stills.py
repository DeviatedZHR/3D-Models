"""Inspect the original historical animation and the new sitting and turning motion on the saved candidate."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
s.frame_set(first);update();exec(tool('render'))
s.frame_set(354);update();exec(tool('studio'))
exec(tool('dolly'))
cam.parent=None
for marker in s.timeline_markers:
 if marker.camera:marker.camera=None
s.camera=cam
shots=[
 (130,'交臂',-14,1.28,(0.,-.032,1.228),5.6),
 (37,'抬臂',24,1.45,(.0,.025,1.357),3.8),
 (403,'换步',42,1.38,(.01,-.022,1.108),5.3),
 (2542+86,'坐姿',26.,1.689,(0.,.161,.662),9.2),
 (2691+111,'双手招呼',-2.,1.187,(0.,-.018,1.338),3.4),
 (2460+37,'转向',-27.,1.924,(.015,-.012,.825),5.2)]
for f,title,ang,scale,offset,el in shots:
 if [a for a in args[3:] if a.isdigit()] and str(f)not in args[3:]:continue
 s.frame_set(f);update();update_footlights()
 p=carrier.matrix_world.translation
 h=carrier.rotation_euler.z
 u=math.cos(h)*offset[0]-math.sin(h)*offset[1]
 v=math.sin(h)*offset[0]+math.cos(h)*offset[1]
 mid=(p.x+u,p.y+v,offset[2])
 hi=detail>=60
 shoot('基石少女-V57-'+title if hi else 'view'+str(f),ang+math.degrees(h),scale,mid,1152 if hi else 351,1536 if hi else 468,el,18 if hi else 4,'Review' if hi else 'Temp/proof')
