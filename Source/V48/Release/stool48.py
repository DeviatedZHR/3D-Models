"""Independent, post-freeze sensitivity run. Do not write to the released solver packets."""
from pathlib import Path
import sys,json,numpy as np,csv
p=Path(__file__).resolve().parent;q=p.parent
sys.path.insert(0,str(q/'Engine'))
import build as b
bb=next(x for x in json.loads((q/'Studio/binding48.json').read_bytes()) if x['role']=='游戏运行版' and x['version']=='V48')
name,lo,hi=next(x for x in bb['props'] if '座垫'in x[0])
a=b.read('seat')
tmp=q/'Scratch/Support';tmp.mkdir(exist_ok=True,parents=True)
b.out=tmp
def run(h):
 raw,P,C,caps,m,cost=b.calc(a,24,plane=h)
 if h:
  b.packet('pose',raw,P,len(a),'seat')
  b.packet('collision',{k:raw[k]+P[k] for k in P},C,len(a),'seat')
 return {k:raw[k]+P[k]+C[k] for k in (940,944,946)},m
pts,m=run(None);other,m1=run(hi[2])
rows=[]
for k in pts:
 for i,(x,y) in enumerate(zip(pts[k],other[k])):
  def bed(v):
   region=np.all((v[:,:2]>=lo[:2])&(v[:,:2]<=hi[:2]),1)&(v[:,2]>=lo[2])
   inside=region&(v[:,2]<hi[2])
   return int(inside.sum()),float((hi[2]-v[inside,2]).max(initial=0)*1000)
  rows.append([i+1,k,1000*m['estimated_seat_plane'][i],m1['seat_contact'][i],*bed(x),*bed(y),1000*np.max(np.linalg.norm(x-y,axis=1))])
with (p/'stool.csv').open('w',encoding='utf8',newline='')as f:
 w=csv.writer(f);w.writerow(['F','mesh','automatic_mm','prop_load','auto_AABB_vertices','auto_AABB_mm','fixed_AABB_vertices','fixed_AABB_mm','proposal_delta_mm']);w.writerows(rows)
r=np.array(rows);i=r[:,0]==64
print(name,hi[2],r[i],r[:,4:8].max(0),[len(np.unique(r[r[:,c]>0,0]))for c in (4,6)],r[:,8].max())
