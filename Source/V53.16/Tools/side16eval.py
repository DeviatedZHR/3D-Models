import sys
from pathlib import Path
rs=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(rs.parent/'V53.15/Tools'))
sys.path.insert(0,str(rs/'Tools'))
from b15 import *
import side16
s,o,src=get15('C1',False)
side16.apply(s,o)
ans={};tmp=rs.parent/'V53.15/Temp'
co=np.load(tmp/'C1_coat.npz');dr=np.load(tmp/'C1_dress.npz');D=dr['p'];df=dr['f'];P=co['p']
for j in [171,37,25,13,130,150,160,0,33,85,145,140,144]:
 activate(s,j);dg=C.evaluated_depsgraph_get()
 co,f=geom(o['0940'],dg);T=tree(co,f)
 si=selfcheck(T,f)
 if len(si):
  l,h=f[si[:,0]],f[si[:,1]];si=si[np.linalg.norm(co[l[:,:,None]]-co[h[:,None,:]],axis=3).min((1,2))>.0005]
 n={k:len(hits(T,tree(*geom(o[k],dg)))) for k in ['Dress','0972','0973']}
 idx,_,_=indexed(o['0940'],dg);ans[str(j)]=idx;v=idx-P[j]
 print(j,len(si),n,np.max(np.linalg.norm(v,axis=1)),flush=True)
np.savez(rs/'Temp/sidecheck.npz',**ans)
