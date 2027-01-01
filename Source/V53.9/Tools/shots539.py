from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base539 import *
import render538 as rr, seam539
rr.dst=O9
bpy.ops.wm.open_mainfile(filepath=str(p9),load_ui=False)
rr.engine()
rr.detail.extend([(37,39,(120,-95,1317),310,(792,616)),(37,-39,(-120,-95,1317),310,(792,616)),(150,90,(0,-195,561),575,(820,650)),(160,90,(0,-172,548),549,(866,690)),(37,-72,(-130,-71,1318),410,(792,616))])
rays={}
for name in ('W1','W2'):
 sc=next(s for s in B.scenes if s.get('trial')==name)
 rays[name]=seam539.ray_test(sc,ids(sc));print('rays',name,rays[name],flush=True)
(A9/'visibility.json').write_text(json.dumps(rays),'utf8')
for name in ('W2','W1'):
 sc=next(s for s in B.scenes if s.get('trial')==name)
 rr.render(sc,name,[12,23,26,25,14,24,27,0,21,11,2,18,9,16,17,6,1]if name=='W2'else [23,24,25,26,27])

