"""Frame-by-frame surface area check and assembly detail for the U1 diagnostic page."""
import sys,json,numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]; U=R/'Temp'; A=R/'Audit'
def load(name):return json.loads((A/(name+'.json')).read_bytes())
x={'source':load('check13')['sha256'],'models':{}}
for k in ['T1','U1']:
 d=dict(np.load(U/(k+'.npz')));tags=d['ids'][d['part']]
 v=np.load(U/('film'+k+'.npy'),mmap_mode='r')
 tri=np.load(U/('tris'+k+'.npy'),mmap_mode='r')
 assert np.array_equal(v[d['frames']],d['v'])
 q=x['models'][k]=dict(sleeves={},seam={},strip={})
 for name in ['0938','0939']:
  z=np.where(tags[tri[0,:,0]]==name)[0];faces=slice(z[0],z[-1]+1)
  stats=[]
  for t in range(171):
   p=v[t,tri[t,faces]].astype('d')
   area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
   stats.append([round(float(area.min()),7),int((area<.01).sum())])
  q['sleeves'][name]=dict(n=len(z),min_mm2=min(l[0]for l in stats),smallest_frame=int(np.argmin([l[0]for l in stats])),under_001_count=sum(l[1]for l in stats))
 i=np.where(tags=='0943')[0][0]
 a=v[:,i+70];b=v[:,i+71]
 l=np.linalg.norm(a-b,axis=1)
 q['seam']=dict(length_mm=l.astype('d').round(5).tolist(),ratio=(l/l[1]).astype('d').round(4).tolist())
 e=d['edge'];e=e[(tags[e[:,0]]=='0943')]
 lines={}
 for frame in [1,37,130,150]:
  p=v[frame].astype('d');center=(p[i+70]+p[i+71])*.5
  pos=(p-center)[:,[0,2]];pos[:,1]*=-1.
  keep=np.linalg.norm(p[e].mean(1)-center,axis=1)<44.
  line=pos[e[keep]];q['strip'][str(frame)]=dict(lines=line.round(3).tolist(),edge=pos[[i+70,i+71]].round(3).tolist(),ctr=center.round(3).tolist())
 print(k,q['sleeves'],q['seam']['length_mm'][1],q['seam']['length_mm'][130])
(A/'quality13.json').write_text(json.dumps(x,separators=(',',':')),'utf8')

