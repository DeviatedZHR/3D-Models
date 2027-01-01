import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from render538 import *
bpy.ops.wm.open_mainfile(filepath=str(p8),load_ui=False);engine()
render(next(s for s in B.scenes if s.get('trial')=='W1'),'W1',[14,15,9,10,16,17,8])
