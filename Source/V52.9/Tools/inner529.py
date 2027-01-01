from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
exec((Path(__file__).parent/'stills.py').read_text('utf8').split('for k in ss:')[0])
for k,s in ss.items():
 C.window.scene=s;s.frame_set(1);C.view_layer.update()
 for o in s.objects:
  if o.type=='MESH' and v8.getid(o)in ['Metal','Pin','Seat','0948','0949','0950']:o.hide_render=True
 local['cloth']=(90,0,0,-103,1275,372)
 local['cloth45']=(45,4,0,-122,1274,330)
 for v in ['cloth','cloth45']:paint(k,1,v)
 for o in s.objects:
  if o.type=='MESH' and v8.getid(o) not in ['0972','Dress','0538','0010']:o.hide_render=True
 local['white']=(90,0,0,-103,1275,372)
 local['white45']=(45,4,0,-122,1274,330)
 local['whitefront']=(0,0,0,-103,1275,425)
 for v in ['white','white45','whitefront']:paint(k,1,v)
