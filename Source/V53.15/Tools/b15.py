from pathlib import Path
import sys,hashlib,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.14/Tools'))
from b14 import *
home=Path(__file__).resolve().parents[1];temp=home/'Temp';audit=home/'Audit';review=home/'Review';prior=home.parent/'V53.14'
sys.path.insert(0,str(home/'Tools'))
p15=home/'Blender/基石少女-V53.15-外衣贴合与灰模精修.blend'
expected14='3e3c9472d6cfe9b0a4275317b029756b71752364b0e0e61f0f51335b53e30824'
idbase=ids
def ids(s):
 o=idbase(s)
 o['Dress']=next(a for a in s.objects if a.get('id524')=='Dress' and not a.hide_render and not a.get('v5313proxy'))
 return o
def initial():
 assert hashlib.sha256(p14.read_bytes()).hexdigest()==expected14
 s,_,a=begin(p14,'B1')
 return s,ids(s),a
def revise(s,o,src):
 from coat15 import apply
 activate(s,171);apply(s,o);activate(s,0)
def get15(tag='C1',source=False):
 if not source:
  bpy.ops.wm.open_mainfile(filepath=str(p15),load_ui=False)
  sc=next(s for s in B.scenes if s.get('trial')==tag);activate(sc,0)
  return sc,ids(sc),srcarm(sc)
 s,o,src=initial()
 if tag=='C1':revise(s,o,src)
 return s,o,src
