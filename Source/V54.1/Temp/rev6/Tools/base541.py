import sys, json, hashlib, bpy,numpy as np
from pathlib import Path
ROOT541=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT541/'Tools'),str(ROOT541.parent/'V53.16/Tools')]
import b16
sys.path.insert(0,str(ROOT541/'Tools'))
from studio535 import engine,shot
C=bpy.context;B=bpy.data
src=next((ROOT541.parent/'V54/Blender').glob('*.blend'))
out=ROOT541/'Blender/基石少女-V54.1-B1-织纹与衣缘.blend'
def load541(tag='A1',file=None):
 bpy.ops.wm.open_mainfile(filepath=str(file or (src if tag=='A1' else out)),load_ui=False)
 s=next(a for a in B.scenes if a.get('trial')==tag);b16.activate(s,171)
 return s,b16.ids(s)

