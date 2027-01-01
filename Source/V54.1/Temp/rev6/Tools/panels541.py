import sys
from pathlib import Path
home=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(home.parent/'V53.16/Tools'))
from cutprobe16 import *
U=home/'Audit'
def stable(m0,m1):
 common=None
 for m in (m0,m1):
  for j in [171,37]:
   t=frame(m['coat'][1],j)
   index=set(map(tuple,np.sort(t,axis=1)))
   common=index if common is None else common&index
 p0,ft=m0['coat'];f=frame(ft,171);center,norm,w=tridata(p0[171],f)
 assert p0.shape==m1['coat'][0].shape
 allowed=np.array([tr in common for tr in map(tuple,np.sort(f,axis=1))])&(w>1e-4)
 zones=stat_points(center)
 zones['innerFront']=zones['front']&(abs(center[:,0])<80)
 zones['armFront']=zones['front']&(abs(center[:,0])>=80)
 table={}
 for k0 in ['front','innerFront','armFront','belly','side','back']:
  sel=zones[k0]&allowed
  t=f[sel];base=w[sel]
  stat=dict(triangles=len(t),panel_cm2=round(base.sum()/100,4),kept_pct=round(100*base.sum()/w[zones[k0]].sum(),5))
  for tag,m in [('A1',m0),('B1',m1)]:
   p=m['coat'][0];gar,face=m['dress']
   d={}
   for j in [171,37]:
    v,n,h=tridata(p[j],t)
    signed,projected,_,tarn,_,rim=surface(gar[j],frame(face,j),v)
    angle=np.rad2deg(np.arccos(np.clip(abs(np.einsum('ij,ij->i',n,tarn)),0,1)))
    d[str(j)]={'signed':qtl(signed,base).round(5).tolist(),'dot':qtl(projected,base).round(5).tolist(),'angle':qtl(angle,base).round(5).tolist(),'rim':int(rim.sum()),'negative':int((signed<0).sum()),'negative_rim':int(((signed<0)&rim).sum()),'over10':round(100*base[signed>10].sum()/base.sum(),4)}
   e=np.unique(np.sort(t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0)
   minimum=np.minimum(*[np.linalg.norm(s['coat'][0][171,e[:,0]]-s['coat'][0][171,e[:,1]],axis=1)for s in (m0,m1)])
   e=e[minimum>1]
   le=np.linalg.norm(p[[171,37]][:,e[:,0]]-p[[171,37]][:,e[:,1]],axis=2)
   stretch=le[1]/le[0]
   ratio=np.minimum(*[np.linalg.norm(s['coat'][0][171,t]-s['coat'][0][171,np.roll(t,-1,1)],axis=2)for s in(m0,m1)])
   overs=((edgeratio(p[171],p[37],t)>1.2)&(ratio>1)).any(1)
   d['edges']=len(e);d['p95']=float(np.percentile(stretch,95));d['peak']=float(stretch.max());d['over20']=100*base[overs].sum()/base.sum()
   stat[tag]=d
  table[k0]=stat
 out={'source':'A1 F171 panel IDs shared by A1,B1 in frames 171,37. All weighted statistics keep A1 F171 triangle areas. Edges are unique and longer than 1 mm in both neutral shapes. Stretch relative to each version F171. Dot and signed refer to nearest point on white fabric.','quantiles':[.5,.9,.95],'rows':table}
 (U/'match541.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
 print('Stable',table['front'])
 return out

m={tag:{p:geo(f['p'],f['f']) for p in ('coat','dress') for f in [np.load(home/'Temp'/f'{tag}_{p}.npz')]} for tag in ['A1','B1']}
stable(m['A1'],m['B1'])
