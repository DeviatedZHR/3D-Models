from pathlib import Path
import sys,hashlib,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.12/Tools'))
from b12 import *
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Tools'))
home=P;temp=P/'Temp';audit=P/'Audit';review=P/'Review';prior=P.parent/'V53.12';C12=prior/'Temp'
p13=P/'Blender/基石少女-V53.13-后幅与腰衬.blend'
expected13='c0ee7fb7c773b106a6c6684ded50a071db69e757a552796c17e8db83db8b6141'
def initial():
 assert hashlib.sha256(p12.read_bytes()).hexdigest()==expected13
 return begin(p12,'Z1')
_ids=ids
def ids(sc):
 return {k:v for k,v in _ids(sc).items() if k}
def add_ons(sc,oo):
 return [m for m in sc.objects if m.type=='MESH' and not m.hide_render and not m.get('surface53') and (m.get('binding13') or m.get('waist13') or m not in oo.values() or m.get('id524')=='Facing' or m.get('id523')=='Facing') and not m.get('stool5311')]
def independent(sc,o):
 # Keep the jacket on the incoming animated fit surface before sleeve binding.
 ref=o['Dress'].copy();ref.name='A1 · 外衣基准面 · Z1 随动'
 sc.collection.objects.link(ref)
 ref.hide_render=True;ref.hide_set(True);ref['v5313proxy']=True
 count=0
 for mod in o['0940'].modifiers:
  if mod.type!='NODES':continue
  for node in mod.node_group.nodes:
   if node.type=='OBJECT_INFO' and node.inputs[0].default_value==o['Dress']:
    node.inputs[0].default_value=ref;count+=1
 assert count==5,count
def revise(sc,o,src):
 activate(sc,0)
 independent(sc,o)
 for part in ['skin13','back13','waist13']:
  if ('skip'+part) not in sys.argv:
   __import__(part).apply(sc,o,src)
   activate(sc,0);C.view_layer.update()
def get13(tag,source=False):
 if not source:return begin(p13,tag)
 sc,o,src=initial()
 if tag=='A1':revise(sc,o,src)
 return sc,o,src
