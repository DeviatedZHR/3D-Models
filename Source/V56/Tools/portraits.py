"""Full-resolution stills from the delivered character, with the same camera-only stage."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('render'));exec(tool('studio'))
cam.parent=None
for f,title,ang,scale,offset,el in [
 (1220,'抬臂近景',5.,1.179,(.089,-.028,1.413),2.1),
 (1032,'转向全身',-21.,1.927,(0.,-.024,.828),4.6),
 (1106,'侧后衣摆',132.,1.545,(0.,.04,1.058),4.2)]:
 s.frame_set(f);update();update_footlights()
 p=carrier.matrix_world.translation
 mid=(p.x+offset[0],p.y+offset[1],offset[2])
 shoot('基石少女-V56-'+title,ang+math.degrees(carrier.rotation_euler.z),scale,mid,1152,1536,el,18,'Review')
