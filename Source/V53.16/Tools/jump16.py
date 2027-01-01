from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b16 import *
ans={}
for tag in ('C1','D1'):
 s,o,src=get16(tag,False)
 samples=[]
 for ij in sorted({*range(143*8,147*8+1),*range(36*8,38*8+1),171*8}):
  s.frame_set(ij//8,subframe=(ij%8)/8);dg=C.evaluated_depsgraph_get()
  p,faces,_=indexed(o['0940'],dg)
  if ij%8==0:
   fld=temp if tag=='D1' else prior/'Temp'
   ref=np.load(fld/f'{tag}_coat.npz')['p'][ij//8]
   assert np.max(abs(ref-p))<.001
  if ij in [1161,1162]:
   # front panel, small crop centred on the opening
   c=np.array([0.,-75.,1178.])
   r=faces[np.all(np.abs(p[faces]-c)<np.array([66.,35.,60.]),axis=(1,2))]
   np.savez(temp/f'jump{tag}{ij}.npz',p=p,f=r)
  results=[]
  for pair in ([509,506],[254,250]):
   ids=np.array(pair);base=p[ids];valid=bool(np.any(np.all(np.isin(ids[:,None,None],faces).any(2),axis=0)))
   results.append([float(np.linalg.norm(base[0]-base[1])),valid,base.tolist()])
  samples.append([ij/8,*results])
 print(tag,[(s[0],round(s[1][0],2),s[1][1]) for s in samples if 144<=s[0]<=146],flush=True)
 ans[tag]=samples
(audit/'jump16.json').write_text(json.dumps(ans))
