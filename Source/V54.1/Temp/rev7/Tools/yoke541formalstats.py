from pathlib import Path
import sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R.parent/'V53.16';sys.path[:0]=[str(R/'Tools'),str(A/'Tools')]
sys.path.insert(0,str(R.parent/'V53.14/Tools'))
from tailor14 import b,bt,bn,L,loops,field
d=np.load(A/'Tools/inner16.npz');s=np.load(A/'Temp/D1_dress.npz')
p=d['base'];f=s['f'];Q=s['p'];si=d['si'];sw=d['sw']
ang=np.deg2rad(148)
def xy(q):
 x,y,z=(q-np.array([69,26,1319])).T
 return np.array([821+(x*np.cos(ang)+y*np.sin(ang))*531/237,242-z*531/237]).T
q=next(t for t in loops(f)if len(t)>200 and np.mean(p[t,0])>0)
jj=np.argmin(p[q,2]);q=np.roll(q,126-jj)

import hashlib
from cutmesh16 import k,rim_samples,distances
skin=np.load(T/'yoke541formal_body.npz')['p']
old=T/'A1_dress.npz'
A1raw=np.load(old);D1raw=np.load(A/'Temp/D1_dress.npz')
assert np.array_equal(A1raw['p'],D1raw['p']) and np.array_equal(A1raw['f'],D1raw['f'])
new=T/'yoke541formal_dress.npz'
res={}
for tag,file in [('A1',old),('B1',new)]:
 q=np.load(file);p=q['p'];f=q['f']
 rings=[r for r in loops(f)if len(r)>140]
 arc=np.concatenate([r for r in rings if p[171,r,0].mean()>0])
 peak,mid=np.max(xy(p[37,arc])[:,1]),np.min(p[37,arc,2])
 aa=[]
 for j in rings:
  x=p[:,j].astype('d');dx=x-np.roll(x,1,1);dy=np.roll(dx,-1,1);an=np.degrees(np.arccos(np.clip((dx*dy).sum(-1)/L(dx)/L(dy),-1,1)));aa.append(an)
 g=np.hstack(aa)
 print(tag,'max',np.max(g),np.max(g[37]),np.percentile(g[37],95),np.percentile(g[171],95),'px',peak,'z',mid,flush=True)
 m={'body':(skin,k.T),'dress':(p,f),'coat':(p,f)}
 rows=rim_samples(m,range(172))
 st=distances(m,[171])['171']['inner']['shell']
 res[tag]=dict(arm_edges=len(g[0]),V=len(p[0]),F=len(f),areaWithin1=st[8],areaP90=st[2],maxRimMm=max(row[5]for regs in rows.values()for row in regs.values()),height37=float(mid),pixel37=float(peak),turns=[dict(p95=float(np.percentile(vals,95)),peak=float(vals.max()),over25=int(np.sum(vals>25)))for vals in g])
print({k:{s:t for s,t in v.items()if s!='turns'}for k,v in res.items()})
res['source']='B1 from formal readback, A1 from V54.1 A1_dress.npz, coordinates and triangles also verified bit-identical to V53.16 D1_dress.npz. Reprojection to source 531 px wide, F037, camera 148deg, center [69,26,1319] mm, width 237 mm.'
res['sha256']=json.loads((R/'Audit/yoke541formal.json').read_text())['sha256']
(R/'Audit/yoke541formalstats.json').write_text(json.dumps(res,indent=1))

