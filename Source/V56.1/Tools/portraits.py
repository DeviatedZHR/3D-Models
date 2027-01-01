"""Independent full-size Cycles views of the delivered animation."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('render'));exec(tool('studio'));cam.parent=None
for idx,title,ang,scale,offset,el in [
 (145,'转身走近',-17.,2.085,(.064,-.010,.912),4.6),
 (191,'挥手近景',7.,1.014,(.114,-.036,1.424),2.6),
 (94,'侧后衣摆',126.,1.959,(-.010,.054,.833),6.)]:
 s.frame_set(first+idx);update();update_footlights()
 p=carrier.matrix_world.translation
 h=carrier.rotation_euler.z
 u=math.cos(h)*offset[0]-math.sin(h)*offset[1]
 v=math.sin(h)*offset[0]+math.cos(h)*offset[1]
 mid=(p.x+u,p.y+v,offset[2])
 shoot('基石少女-V56.1-'+title if detail>60 else 'view'+str(idx),ang+math.degrees(h),scale,mid,1152 if detail>60 else 342,1536 if detail>60 else 456,el,24 if detail>60 else 5,'Review' if detail>60 else 'Temp/proof')
