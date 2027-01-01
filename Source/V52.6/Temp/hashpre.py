import sys,bpy,json
from pathlib import Path
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'Tools'));sys.dont_write_bytecode=True
from check import *
bpy.ops.wm.open_mainfile(filepath=str(D/'Temp/prelinks.blend'),load_ui=False,use_scripts=False)
d={}
for s in B.scenes:
 m=meshdata(s);d[s['trial']]=fingerprint(m,m)
(D/'Temp/pre_hash.json').write_text(json.dumps(d),'utf8')
