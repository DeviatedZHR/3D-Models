from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
import roll541guard
expected=np.load(T/'rollcandidate.npy',mmap_mode='r')[0];arr=np.zeros_like(expected)
s,o=load541('B1',out)
roll541guard.apply(s,o);C.view_layer.update()
obs=['0972','Facing','0940','Dress']
report=dict(source=hashlib.sha256(out.read_bytes()).hexdigest(),prediction='roll541 applied in memory on B1',roll=hashlib.sha256((R/'Tools/roll541guard.npz').read_bytes()).hexdigest(),objects=['0937 self',*obs,'0943 self'],frames={})
for j in dict.fromkeys([171,37,130,16,145,150,160,*range(172)]):
 s.frame_set(j);dg=C.evaluated_depsgraph_get()
 v,f=b16.geom(o['0937'],dg);tr=b16.tree(v,f)
 arr[j]=v
 u,h=b16.geom(o['0943'],dg);st=b16.tree(u,h)
 checks=[len(b16.selfcheck(tr,f)),*[len(b16.hits(tr,b16.tree(*b16.geom(o[k],dg))))for k in obs],len(b16.selfcheck(st,h))]
 report['frames'][j]=checks
 if j in [171,37,130,160,150] or sum(checks):print('sample',j,checks,'err',np.abs(arr[j]-expected[j]).max(),flush=True)
report['maxerr']=float(np.max(abs(arr-expected)))
report['counts']=np.asarray(list(report['frames'].values())).sum(0).tolist()
old=np.load(T/'collarraw.npz')['0937'];B1=np.load(T/'collarPeaks.npy')[4]
report['widths']={f'{i}-{j}':[float(np.linalg.norm(v[171,i]-v[171,j]))for v in (old,B1,arr)] for i,j in [(223,225),(138,141),(141,147),(145,150),(150,153),(225,230),(226,228),(147,152)]}
print(report['counts'],report['widths'],flush=True)
(R/'Audit/rollGuardProof.json').write_text(json.dumps(report,indent=1),'utf8')
np.save(T/'rollGuardPred.npy',arr)


