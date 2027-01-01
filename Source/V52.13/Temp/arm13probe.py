import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd()/'Tools'),str(Path.cwd().parent/'V52.12/Tools')]
from core12 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc);ar=rigof(sc)
import sleeve12 as sl

for n in ['0938','0939','0954','0941','0000','0955']:
 o=ob[n];m=o.data
 print(n,len(m.vertices),len(m.polygons),m.has_custom_normals,[(k.name,k.value)for k in m.shape_keys.key_blocks])
 print('attrib',[(k.name,k.domain)for k in m.attributes])
 for md in o.modifiers:
  print(md.name,md.type)
  if md.type=='NODES':print([(nd.type,[(s.name,s.default_value) for s in nd.inputs if not s.is_linked and s.type in ['OBJECT','INT','VALUE']][:3])for nd in md.node_group.nodes if nd.type in ['ATTRIBUTE','INPUT_NAMED_ATTRIBUTE','SAMPLE_INDEX','INPUT_INDEX','OBJECT_INFO','INDEX_OF_NEAREST','PROXIMITY','SET_POSITION']][:16])
 if n in ('0938','0939'):
  p=sl.points(m);dg=sl.points(sl.mesh(o));print('p',p.min(0),p.max(0),'displace f0',np.percentile(sl.lengths(dg-p),[0,20,50,80,95,100]),'group',[(g.index,g.name)for g in o.vertex_groups])

