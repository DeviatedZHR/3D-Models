from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'));exec(tool('render'))
cam.parent=None
for item in args[3:]:
 f,az=map(int,item.split('/'));sample(f)
 root=carrier.matrix_world.translation;ang=az+math.degrees(carrier.rotation_euler.z)
 wrist=ks.pose.bones['DEF-Wrist.L'].head
 print(f,'root',coords(root),'wrist',coords(wrist),'arm',coords(ks.pose.bones['DEF-Forearm_1.L'].head),flush=True)
 shoot(tag+'_'+item.replace('/','_'),ang,2.19,(root.x,root.y-.045,.945),3*detail,4*detail,6,5)
