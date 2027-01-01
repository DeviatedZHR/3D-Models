from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render52 import *
sc=scene_open(D/'Blender/V52-基石少女.blend')
studio(sc);sc.cycles.device='CPU'
sc.cycles.samples=5
def keep(o,stage):
 if o.name.startswith('V52.'):
  return o.name.startswith(('V52.Dress','V52.Lining'))
 if not o.name.startswith('Game_'):return False
 i=int(o.name[-4:])
 # Gray swatch and collar are already covered; include their lining, body and head.
 core=(9<=i<=558 or 959<=i<=966 or i in [972,973,975,945,946,947])
 side=(i in [944,951,952])
 return core or (stage>=1 and side) or (stage>=2 and i not in (953,))
for stage in [0,1,2]:
 for o in sc.objects:
  if o.type=='MESH':o.hide_render=not keep(o,stage)
 for ang in [0,35,180]:
  camera(sc,ang);shot(sc,'step'+str(stage)+'-'+str(ang))

