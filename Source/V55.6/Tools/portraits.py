from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('render'));exec(tool('studio'))
cam.parent=None
for f,n,ang,scale,mid,el in [(591,'转身',-31,1.938,(-.008,.028,.834),5.),(705,'坐姿',-51,1.66,(-.014,.237,.686),5.7),(799,'抬臂',-12,.812,(-.073,-.032,1.379),1.7)]:
 s.frame_set(f);update();update_footlights();shoot('基石少女-V55.6-'+n,ang,scale,mid,1152,1536,el,18,'Review')
