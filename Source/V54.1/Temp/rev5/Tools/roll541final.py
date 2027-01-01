from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
expected=np.load(T/'rollGuardPred.npy')
obs=['0972','Facing','0940','Dress','0943']
report=dict(sha=hashlib.sha256(out.read_bytes()).hexdigest(),objects=['0937 self',*obs,'0943 distinct contact (>0.0005 mm closest seam vertex pair)','0943 self'],frames={})
vByTag={}
for tag in ('B1','A1'):
 s,o=load541(tag,out)
 values=np.zeros_like(expected);fr=report['frames'][tag]={}
 for j in dict.fromkeys([171,37,130,16,145,150,160,*range(172)]):
  s.frame_set(j);dg=C.evaluated_depsgraph_get()
  v,f=b16.geom(o['0937'],dg);tr=b16.tree(v,f)
  values[j]=v
  u,h=b16.geom(o['0943'],dg);st=b16.tree(u,h)
  pair=np.asarray(b16.hits(tr,st),dtype=int).reshape(-1,2)
  unique=np.linalg.norm(v[f[pair[:,0]]][:,:,None]-u[h[pair[:,1]]][:,None,:],axis=3).min((1,2))>.0005
  checks=[len(b16.selfcheck(tr,f)),*[len(b16.hits(tr,b16.tree(*b16.geom(o[k],dg))))for k in obs[:-1]],len(pair),int(unique.sum()),len(b16.selfcheck(st,h))]
  fr[j]=checks
  if j in [171,37,130,160,150]:print('sample',tag,j,checks,flush=True)
 np.save(T/f'rollFinal{tag}.npy',values)
 vByTag[tag]=values
 report[tag]={'intersection_counts':np.sum(np.asarray(list(fr.values())),axis=0).tolist()}
 if tag=='B1':report[tag]['max_prediction_error_mm']=float(np.abs(expected-values).max())
a=vByTag['A1'];b=vByTag['B1']
e=np.unique(np.sort(np.vstack([f[:,[j,(j+1)%3]] for j in range(3)]),axis=1),axis=0)
moved=np.linalg.norm(a-np.load(T/'rollPred.npy'),axis=-1).max(0)>.002
e=e[moved[e].any(1)]
keep=np.ones(len(e),bool)
for v in (a,b):keep&=np.linalg.norm(v[171,e[:,0]]-v[171,e[:,1]],axis=-1)>1.
e=e[keep]
report['comparison_scope']='Same 621 edges changed by original profile before dynamic guard; the full 87-edge guard has its own table.'
report['edges']=len(e)
report['changed']=int(moved.sum())
report['scope']='Saved project. 0937 lapel. Edges incident to vertices displaced by >0.002mm, both neutral lengths >1mm. Denominator per version F171. A1 F171 triangles. Intersection counts for 172 integer frames; 0943 includes construction overlap.'
for tag,p in vByTag.items():
 l=np.linalg.norm(p[:,e[:,0]]-p[:,e[:,1]],axis=2);r=l/l[171]
 report[tag].update(all_peak=float(r.max()),F037_peak=float(r[37].max()),F037_p95=float(np.percentile(r[37],95)),F037_p50=float(np.percentile(r[37],50)))
 print(tag,report[tag],flush=True)
assert hashlib.sha256(out.read_bytes()).hexdigest()==report['sha']
(R/'Audit/rollAnim.json').write_text(json.dumps(report,indent=1),'utf8')




