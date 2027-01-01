from pathlib import Path
A=Path(__file__).resolve().parent
p=A/'b13.py';s=p.read_text('utf8').replace("def revise(sc,o,src):",'''_ids=ids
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
def revise(sc,o,src):''').replace(" for part in ['skin13'"," independent(sc,o)\n for part in ['skin13'")
p.write_text(s,'utf8')
p=A/'eval13.py';s=p.read_text('utf8').replace('a,bs,data','a,boneset,data').replace('for b in bs])','for b in boneset])')
p.write_text(s,'utf8')

