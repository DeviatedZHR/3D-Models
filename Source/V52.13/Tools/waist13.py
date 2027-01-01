"""Wide waist audit across the same five garment panels as the silhouette check."""
import numpy as np,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];U=R/'Temp';A=R/'Audit'
report={'source':json.loads((A/'check13.json').read_bytes())['sha256'],'models':{}}
for k in ['T1','U1']:
 d=np.load(U/f'{k}.npz');tag=d['ids'][d['part']];v=np.load(U/f'film{k}.npy',mmap_mode='r')
 f=d['f'];f=f[np.isin(tag[f[:,0]],['0940','Dress','Cascade','Turn','Middle'])]
 e=np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0)
 def measure(frame):return np.linalg.norm(v[frame,e[:,0]]-v[frame,e[:,1]],axis=1)
 x,y,z=v[1,e].mean(1).T
 e=e[(measure(1)>2)&(z>=680)&(z<1160)&(np.abs(x)<=240)]
 length=measure(1);z=v[1,e].mean(1)[:,2];labels=tag[e[:,0]]
 a=np.asarray([measure(j)/length for j in range(1,171)])
 record={}
 for name,t in [('lower',z<1070),('band',z>=1070),('both',z>0)]:
  w=a[:,t];counts=(w>2.).sum(1);s=(a[159]>2.)&t
  record[name]=dict(n=int(t.sum()),counts=counts.tolist(),peak=round(float(w.max()),4),at160=int(s.sum()),by160={k1:int((labels[s]==k1).sum()) for k1 in np.unique(labels[s])},frames=int((counts>0).sum()),max_frame=int(counts.argmax()+1),high=int(counts.max()))
  print(k,name,record[name]['frames'],record[name]['at160'],record[name]['by160'],record[name]['high'],record[name]['max_frame'],record[name]['peak'])
 report['models'][k]=record
(A/'waist13.json').write_text(json.dumps(report),'utf8')

