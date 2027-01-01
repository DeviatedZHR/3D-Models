from pathlib import Path
import sys,hashlib,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.13/Tools'))
from b13 import *
home=Path(__file__).resolve().parents[1];temp=home/'Temp';audit=home/'Audit';review=home/'Review';prior=home.parent/'V53.13'
sys.path.insert(0,str(home/'Tools'))
p14=home/'Blender/基石少女-V53.14-贴身内搭与裁片.blend'
expected14='9f217d2f76a0039ccc03dbbcc122913ec49299ca757e14fe98693eeecdb109c0'
idbase=ids
def ids(s):
 o=idbase(s)
 o['Dress']=next(a for a in s.objects if a.get('id524')=='Dress' and not a.hide_render and not a.get('v5313proxy'))
 return o
def initial():
 assert hashlib.sha256(p13.read_bytes()).hexdigest()==expected14
 s,_,a=begin(p13,'A1')
 return s,ids(s),a
def revise(s,o,src):
 from shell14 import apply
 activate(s,171);apply(s,o);activate(s,0)
def get14(tag='B1',source=False):
 if not source:
  bpy.ops.wm.open_mainfile(filepath=str(p14),load_ui=False)
  sc=next(s for s in B.scenes if s.get('trial')==tag);activate(sc,0)
  return sc,ids(sc),srcarm(sc)
 s,o,src=initial()
 if tag=='B1':revise(s,o,src)
 return s,o,src

