from pathlib import Path
import sys,os,hashlib
R11=Path(__file__).resolve().parents[1];U11=R11/'Temp';A11=R11/'Audit';V11=R11/'Review'
sys.path[:0]=[str(R11/'Tools'),str(R11.parent/'V53.10/Tools')]
from base5310 import *
p11=R11/'Blender/基石少女-V53.11-坐姿与肩口.blend'
oldhash='02aada0653bb2ff260087b8725a3b280ba97c57d30e3ab4a56a21b3f361baf55'
def y0():
 assert hashlib.sha256(p10.read_bytes()).hexdigest()==oldhash
 return begin(p10,'X1')
def add_ons(sc,oo):
 return [m for m in sc.objects if m.type=='MESH' and not m.hide_render and not m.get('surface53') and (m not in oo.values() or m.get('id524')=='Facing' or m.get('id523')=='Facing') and not m.get('stool5311')]
def prepare(s,tag):
 activate(s,0)
 o=ids(s);src=srcarm(s)
 if tag!='Y0':
  import body5311
  body5311.apply(s,o,src)
  activate(s,0)
 if tag in ['Y2','Y3']:
  import skirt5311
  skirt5311.apply(s,o,src)
  activate(s,0)
 if tag=='Y3':
  import shoulder5311
  shoulder5311.apply(s,o,src)
  activate(s,0)
 print('extras',tag,[m.name for m in add_ons(s,o)],flush=True)
 return s,o,src
def get5311(n,source=False):
 if not source:return begin(p11,n)
 s,o,src=y0();return prepare(s,n)
