exec((__import__('pathlib').Path(__file__).parent/'neutral.py').read_text().split("sc=ss['UR2']")[0])
sc=ss['RR2'];C.window.scene=sc;sc.frame_set(1)
for ob in sc.objects:
 if ob.type=='MESH' and test.getid(ob) not in ['0972','Dress','0538','0010']:ob.hide_render=True
for key in ['r90','r45']:paint(sc,key,'white-'+key,(783,979))
