from pathlib import Path
import numpy as np,json,hashlib
root=Path(__file__).resolve().parents[1]
temp=root/'Temp'
sha=hashlib.sha256(next((root/'Blender').glob('*.blend')).read_bytes()).hexdigest()
def front(v,f,y):
 a,b,c=v[f].transpose(1,0,2)
 A=(b-a)[:,[1,2]];B=(c-a)[:,[1,2]]
 def cr(A,B):return A[:,0]*B[:,1]-A[:,1]*B[:,0]
 det=cr(A,B);det[abs(det)<1.e-8]=np.nan
 out=[]
 for z in range(1130,1221):
  w=np.array([y,z])-a[:,[1,2]]
  x=cr(w,B)/det;d=cr(A,w)/det
  keep=(x>=-1.e-6)&(d>=-1.e-6)&(x+d<=1.000001)
  pts=(a[:,0]+(b[:,0]-a[:,0])*x+(c[:,0]-a[:,0])*d)[keep]
  assert min(pts)<-45 and max(pts)>45
  out.append([pts.max(),-pts.min()])
 return np.array(out)
def inspect(tag):
 data=np.load(temp/f'side{tag}_mesh.npz');assert data['sha']==sha
 v,f=data['v'],data['f']
 cuts={}
 for y in [-20,-10,0,7,10]:
  w=front(v,f,y)
  peak=np.max(w[40:76]-np.linspace(w[40],w[75],36),axis=0)
  kink=np.abs(np.diff(np.rad2deg(np.arctan(np.diff(w,axis=0))),axis=0))
  cuts[str(y)]={'peak':peak.tolist(),'P95deg':np.percentile(kink,95,axis=0).tolist(),'profile':w.round(5).tolist()}
 return cuts
result={tag:inspect(tag)for tag in ['C1','D1']}
result['source']=sha
result['method']='Blue coat evaluated at F171. Intersect the original triangles with fixed Y and Z planes and take extrema [max X, -min X] in rear image order, from Z=1130 to 1220 every 1 mm. peak is maximum outward excursion from straight chord between Z=1170 and 1205 mm. P95deg gives 95th percentile of absolute adjacent tangent changes across entire cut.'
(root/'Audit/side16.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
for tag in ['C1','D1']:
 print(tag)
 for y,s in result[tag].items():print(y,np.round(s['peak'],2),np.round(s['P95deg'],2))

