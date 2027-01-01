from pathlib import Path
import json
p=Path(__file__).resolve().parent
def rd(z):return json.loads((p/(z+'.json')).read_text('utf8'))
def title(n):
 return n.get('image')or n.get('group','').replace('Arknights: Endfield_','')or n.get('label') or n.get('operation')or n.get('blend_type')or n['name']
class Graph:
 # key: (context,index,socket), where context describes nested instances.
 def __init__(self,d,m):
  self.d=d;self.seen={};self.edges={};self.ct={():m};self.material=m
  for j,n in enumerate(self.tree(())):
   if n['type']=='OUTPUT_MATERIAL'and n.get('is_active_output'):self.visit(((),j,-1))
 def tree(self,c):return self.d['group'if c else'mat'][self.ct[c]]['nodes']
 def node(self,q):return self.tree(q[0])[q[1]]
 def fmt(self,q):
  n=self.node(q);return title(n)+(':'+n['o'][q[2]][0]if len(n['o'])>1 and q[2]>=0 else '')
 def visit(self,q):
  if q in self.seen:return
  c,j,o=q;n=self.node(q);self.seen[q]=n
  def edge(w,label):
   self.edges.setdefault(w,[]).append([q,label]);self.visit(w)
  if n['type']=='GROUP' and o>=0:
   h=c+(j,);self.ct[h]=n['group']
   for k,g in enumerate(self.tree(h)):
    if g['type']=='GROUP_OUTPUT'and g.get('is_active_output',1):edge((h,k,o),'return')
   return
  if n['type']=='GROUP_INPUT':
   if not c:return
   edge((c[:-1],c[-1],-o-2),n['o'][o][0]);return
  for k,(lab,val,*src)in enumerate(n['i']):
   if (n['type']=='GROUP_OUTPUT' and k!=o)or (o<=-2 and k!=-o-2):continue
   for i,t in src:edge((c,i,t),lab)
 def paths(self,q,maxlen=6):
  def gen(t,term,out,visited):
   if term==0 or t not in self.edges:yield out;return
   for v,lab in self.edges[t]:
    if v in visited:continue
    n=self.node(v)
    if n['type']in ('GROUP_OUTPUT','REROUTE','GROUP_INPUT','GROUP')and v[2]>=0:yield from gen(v,term,out,visited|{v})
    else:yield from gen(v,term-1,out+[self.fmt(v)+'('+lab+')'],visited|{v})
  from itertools import islice
  return list(islice(gen(q,maxlen,[],{q}),24))

