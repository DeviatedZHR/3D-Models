from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
def dd(v):
 if hasattr(v,'__len__') and not isinstance(v,str):return str(tuple(round(float(x),4) for x in v))
 return str(round(v,5)) if isinstance(v,float) else str(v)
def describe(t):
 if t.name in d:return
 ll=[];d[t.name]=ll
 for i,n in enumerate(t.nodes):
  out=str(i)+' '+n.name+' ['+n.label+'] '
  if n.type=='GROUP':
   out+=n.node_tree.name+' '
   describe(n.node_tree)
  for p in n.inputs:
   if p.is_linked:out+=p.name+'=@'+str(list(t.nodes).index(p.links[0].from_node))+' '
   elif p.enabled and hasattr(p,'default_value') and n.type!='BSDF_PRINCIPLED':out+=p.name+'='+dd(p.default_value)+' '
  if n.type in ('VALUE','RGB'):out+=dd(n.outputs[0].default_value)
  if n.type=='VALTORGB':out+=' '.join(str(round(p.position,3))+'='+dd(p.color) for p in n.color_ramp.elements)
  ll.append(out)
d={}
with open(base/'Audit'/'mats.txt','w',encoding='utf8') as f:
 for k in ('0010','0538','0539','0009','0940','0938','0939','Dress','0948','0949','0950','0951','0952'):
  try:o=get(k)
  except:continue
  for m in o.data.materials:
   if not m or not m.node_tree:continue
   print(k,m.name,file=f)
   m.node_tree.name # non-unique material node tree key
   q=m.node_tree
   if q.name in d:continue
   describe(q)
   d['~'+m.name]=d.pop(q.name)
 for t in bpy.data.node_groups:
  if t.type=='SHADER' and t.name.startswith('55'):describe(t)
 for i,(k,v) in enumerate(d.items()):
  print(i,k,len(v),file=f)
  (base/'Temp'/('mt'+str(i)+'.txt')).write_text('\n'.join(v),'utf8')
