import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from ctx538 import *
import cloth538
s,oo,src=begin(p8,'W1')
cloth538.side(s,oo,src)
activate(s,171)
bpy.ops.wm.save_as_mainfile(filepath=str(U8/'w1side.blend'),compress=True,relative_remap=False)

