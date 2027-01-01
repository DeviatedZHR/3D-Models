from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'shared/v32'))
from seg import *
v=root/'v35/hair';delta=np.load(v/'delta.npz');Q=delta['Q'];D=delta['D']*1000;P=Q+D
sections={}
def sample(X,e,z):
 a=X[e];b=a[:,1]-a[:,0];t=(z-a[:,0,2])/(b[:,2]+1e-10);q=(a[:,0]+t[:,None]*b)[(t>=0)&(t<1),:2]
 if len(q)<5:return None
 w,basis=np.linalg.eigh(np.cov(q.T));h,w=np.ptp(q@basis,axis=0)
 return [float(np.round(v,4))for v in [h,w,w/h]]
for j in seg(1543):
 if not np.any(delta['labels'][j]):continue
 E0=E[np.isin(E,j).all(1)]
 for z in [1460,1475,1490,1505,1520]:
  row={n:sample(X,E0,z)for n,X in [('PMX',R),('V34',Q),('V35',P)]}
  if all(row.values()):sections[str(j[0])+'/'+str(z)]=row
report=json.loads((v/'check.json').read_text('utf8'));base=np.load(v/'base.npz')
report.update({'sourcePMX':source['sha256'],'self_pairs_before':len(base['ii']),'changed_005mm':int(np.count_nonzero(np.linalg.norm(D,axis=1)>.05)),'max_displacement_mm':float(np.linalg.norm(D,axis=1).max()),'branches':[int(x)for x in np.unique(delta['labels'])if x!='' and x>0],'sections_minor_major_mm_aspect':sections})
for name in ['15547/1490','17047/1490','12119/1440','11731/1460','976/1490','1895/1475','14652/1475']:
 print(name,sections.get(name))
(v/'review.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')