import sys
sys.dont_write_bytecode=True
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
import verify47 as v
v.root=p.parents[1]/'V47'
ref={}
for game in (True,False):
 r=v.check(game,False,ref)
 assert r['cloth_mm']<.01 and r['body_mm']<.1
