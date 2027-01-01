from pathlib import Path
import sys,hashlib,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b16 import *
from studio535 import engine,shot
hash16=hashlib.sha256(p16.read_bytes()).hexdigest()
assert p16.stat().st_size>100000000
for tag in ['C1','D1']:
 sc,o,src=get16(tag)
 activate(sc,171)
 pc,fc=geom(o['0940'],C.evaluated_depsgraph_get())
 np.savez(temp/f'side{tag}_mesh.npz',v=pc,f=fc,sha=hash16)
 engine();sc.render.image_settings.file_format='WEBP'
 raw=[a for a in sc.objects if a.type=='MESH' and not a.hide_render]
 gr=mat(tag+' · 同光灰模',(.52,.56,.63))
 for ob in raw:
  for slot in ob.material_slots:slot.link='OBJECT';slot.material=gr
 for name,ang,ctr,width in [('whole',180,(0,-12,1182),473),('waist',180,(0,-12,1182),298),('oblique',154,(66,2,1182),191)]:
  path=temp/f'side{tag}_{name}.webp'
  shot(sc,path,171,ang,ctr,width,(820,616),10,0)
 sc.render.use_persistent_data=False
assert hash16==hashlib.sha256(p16.read_bytes()).hexdigest()
print('Complete',hash16)

