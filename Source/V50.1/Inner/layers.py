"""Face and edge contact policy, game-local integer indices. No masks affect rendering or metrics."""
from basis import *
import json,csv
D=Path(__file__).resolve().parent
patch=np.load(D/'patch.npz')
fitted=patch['id946'];apron=np.load(D/'support.npz')['skirt']
def classify(k,V,F):
 E=np.stack([F,np.roll(F,-1,axis=1)],axis=-1).reshape(-1,2)
 raw,ri,rn=np.unique(np.sort(E,axis=1),axis=0,return_inverse=True,return_counts=True)
 _,u=np.unique(V,axis=0,return_inverse=True)
 phys,gi,gn=np.unique(np.sort(u[E],axis=1),axis=0,return_inverse=True,return_counts=True)
 gi=gi.reshape(-1,3);ri=ri.reshape(-1,3)
 def edge(i,h):
  j=3*i+h;a,b=E[j];count=gn[gi[i,h]]
  if count>2:return 'assembly_review'
  if k==975:
   sa=l['anchors'][a];sb=l['anchors'][b]
   if min(sa,sb)>=0:return 'fixed_yoke' if min(sa,sb)>=sk.sel(947).start else 'fixed_bib'
  elif {int(a),int(b)}=={2009,2011}:return 'fixed_bib'
  if count==2:return 'split' if rn[ri[i,h]]==1 else 'inside'
  Z=V[[a,b],2].mean()
  if k==975:return 'shoulder_open' if Z>1190 else 'shorts_overlap'
  return 'bib_overlap' if Z>1090 else 'waist_overlap'
 seq=[]
 for i,row in enumerate(F):
  x,y,z=V[row].mean(0)
  area='L' if x>0. else 'R'
  roles=[edge(i,h)for h in range(3)]
  if k==975:
   part='upper' if z>1190 else ('trunk'if z>1005 else 'overlap')
   allowed='0972' if part!='overlap'else '0972|0973'
   pin=int(np.sum(l['anchors'][row]>=0))
  else:
   part='bib'if z>=1080 else ('waist'if z>=994 else ('hem'if z<800 else 'skirt'))
   allowed='0975' if part in ('bib','waist')else '0975|0973|0972_thigh'
   pin=int(np.isin(row,[2009,2011]).sum())
  seq.append(dict(mesh=k,tri=i,a=row[0],b=row[1],c=row[2],side=area,sector='anterior'if -y>abs(x)*.5 else 'posterior' if y>abs(x)*.5 else 'flank',piece=part,skin_coverage='required',design_opening_edge=int('shoulder_open'in roles),surface_contact_no_cross=allowed,slip='away_from_pins' if pin else 'tangential',pinned=pin,ab=roles[0],bc=roles[1],ca=roles[2],new_weights=int(k==946 and np.isin(row,fitted).any()),thigh_support_seed=int(k==946 and np.isin(row,apron).any())))
 stats=dict(vertices=len(V),triangles=len(F),unique_xyz=len(np.unique(u)),indexed_boundary=int((rn==1).sum()),indexed_nonmanifold=int((rn>2).sum()),coincident_boundary=int((gn==1).sum()),coincident_nonmanifold=int((gn>2).sum()),assembly_review=[q['tri'] for q in seq if 'assembly_review' in q.values()])
 return seq,stats
if __name__=='__main__':
 rows=[];meta={}
 for k,V,F in [(975,l['pos'].astype(float)*1000,l['faces']),(946,p,t)]:
  seq,stats=classify(k,V,F)
  rows.extend(seq);meta[str(k)]=stats
 with (D/'layers.csv').open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 (D/'layers.json').write_text(json.dumps(meta,indent=2),'utf8')
 print(meta)

