from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom, selfcheck, tree, hits
from base541 import ROOT541,out,load541,src
R=ROOT541; T=R/'Temp'; A=R/'Audit'
ch=hashlib.sha256(out.read_bytes()).hexdigest()
print(ch,flush=True)
s,o=load541('B1',out)
skin=o['0972'].copy()
for m in list(skin.modifiers):
 if m.type=='MASK':skin.modifiers.remove(m)
s.collection.objects.link(skin)
p0=np.load(T/'yoke541opt6_dress.npz')
d0=p0['p'];f0=p0['f']
D=[];S=[];res=[]
for i in range(172):
 b16.activate(s,i);dg=C.evaluated_depsgraph_get()
 p,f=geom(o['Dress'],dg);q,t=geom(skin,dg)
 D.append(p);S.append(q)
 assert np.array_equal(f,f0)
 td=tree(p,f);row={'f':i,'self':len(selfcheck(td,f)),'body':len(hits(td,tree(q,t))),'max_delta_mm':float(np.max(abs(d0[i]-p)))}
 for key in ['0940','0937','Facing','0938','0939','0943']:
  row[key]=len(hits(td,tree(*geom(o[key],dg))))
 res.append(row)
 if i%30==0 or i in [37,171]:print(row,flush=True)
assert ch==hashlib.sha256(out.read_bytes()).hexdigest()
np.savez(T/'yoke541formal_dress.npz',p=np.asarray(D,dtype='f'),f=f)
np.savez(T/'yoke541formal_body.npz',p=np.asarray(S,dtype='f'),f=t)
(A/'yoke541formal.json').write_text(json.dumps(dict(sha256=ch,samples=172,rows=res),indent=1))
