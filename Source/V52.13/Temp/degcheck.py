import sys,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core13 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='U1');activate(sc,0);ob=ids(sc)
for k in ['0938','0939']:
 m=ob[k].data;j=json.loads(Path('Audit/build.json').read_bytes())['sleeve13'][k];a={i+j['before']:set(v)for i,v in enumerate(j['midpoint_edges'])}
 qu=[];tris=[]
 for f in m.polygons:
  v=list(f.vertices)
  for idx in v:
   if idx in a and a[idx]<=set(v):
    (qu if len(v)==4 else tris).append((v,idx))
 print(k,len(qu),len(tris),qu[:4],tris[:4],[(x.name,x.type)for x in ob[k].modifiers])

