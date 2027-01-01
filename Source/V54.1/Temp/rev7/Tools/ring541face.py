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
import ring541
b16.activate(s,171);dg=C.evaluated_depsgraph_get();fv=[];ft=[]
for k in ring541.ids:
 p,f=geom(o[k],dg);ft.append(f+sum(map(len,fv)));fv.append(p)
rg=np.vstack(fv);rf=np.vstack(ft)
file=T/'ring541formal.npz'
with np.load(file) as data:
 assert data['sha'].item()==ch
 assert np.max(np.abs(rg-data['p'][171]))<.0001
 values=dict(data)
values['f']=rf
np.savez(file,**values)
print(ch,'ring F171 topology confirmed',rf.shape)
