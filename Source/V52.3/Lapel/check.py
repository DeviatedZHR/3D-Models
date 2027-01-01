"""Run with Blender in background mode, V52.2 and base V51.x dependencies needed."""
import sys, json
sys.dont_write_bytecode=True
from pathlib import Path
D23=Path(__file__).resolve().parent
sys.path.insert(0,str(D23));sys.path.insert(0,str(D23.parents[1]/'V52.2/Shoulder'))
from support import *
import lapel as L
from mathutils.bvhtree import BVHTree
from itertools import combinations_with_replacement
src_file=D23.parent/'Hybrid/G0.npz'
P.update(L.P)
with np.load(R/'V52.2/Mapping/F2.npz') as a:
 for n,j in [('0972',972),('Dress',1001)]:
  P[j]=a[n+'_p'].astype(float)*1000;F[j]=a[n+'_f']
assert src_file.is_file()
if src_file.is_file():
 with np.load(src_file) as a:
  P[972]=a['Body_p'].astype(float)*1000
  P[1001]=a['Dress_p'].astype(float)*1000
ref={i:(p*.001).astype('<f4')for i,p in P.items()if i not in (944,945,946,947,951,975)}
def tree(i,q):return BVHTree.FromPolygons(q[i].tolist(),F[i].tolist(),all_triangles=True)
def hits(i,j,T,q):
 pairs=T[i].overlap(T[j])
 if i==j:
  pairs=[(x,y)for x,y in pairs if x<y]
 if not len(pairs):return set()
 pairs=np.asarray(pairs,int)
 a,b=pairs.T
 d=q[i][F[i][a],None,:]-q[j][F[j][b]][:,None,:,:]
 return set(map(tuple,pairs[np.min((d*d).sum(3),axis=(1,2))>4e-12].tolist()))
oth={i:tree(i,ref)for i in ref if i not in alter}
pairs=[(i,j)for i,j in combinations_with_replacement(sorted(ref),2)if i in alter or j in alter]
def build(q):
 t={**oth,**{i:tree(i,q)for i in alter}}
 h={k:H for k in pairs if (H:=hits(*k,t,q))}
 return t,h
T0,H0=build(ref)
def run(a,verbose=False,**kw):
 q={**ref,**L.make(a,**kw)} if a else ref
 for i,j,m,n in B['joined']:assert np.array_equal(q[i][j],q[m][n])
 for j,m,n in B['anchors974']:assert np.array_equal(q[974][j],q[m][n])
 t,h=build(q)
 new={(i,j):len(items)for (i,j),items in h.items()if (i,j)not in H0}
 change={str(k):[len(H0.get(k,[])),len(h.get(k,[]))] for k in set(H0)|set(h)if len(H0.get(k,[]))!=len(h.get(k,[]))}
 stats={}
 for i in alter:
  def norms(p):
   a,b,c=p[F[i]].transpose(1,0,2)
   return np.cross(b-a,c-a)
  p=q[i].astype(float)*1000.
  n,m=norms(P[i]),norms(p)
  d=np.linalg.norm(n,axis=1);e=np.linalg.norm(m,axis=1);mask=d>.01
  ang=np.degrees(np.arccos(np.clip(np.sum(n[mask]*m[mask],axis=1)/(d[mask]*e[mask]),-1.,1.)))
  ratio=e[mask]/d[mask]
  delta=np.linalg.norm(P[i]-p,axis=1)
  stats[i]={'moved':int((delta>.0001).sum()),'max_mm':float(delta.max()),'max_angle':float(ang.max()),'flipped':int((np.sum(n*m,axis=1)<0).sum()),'area_ratio':[float(ratio.min()),float(ratio.max())]}
  if verbose and (ang.max()>60.):print(i,'angle',ang.max(),P[i][F[i][mask][ang.argmax()]])
 if verbose:
  for k in new:
   i,j=k
   for a1,b1 in list(h[k])[:3]:
    print(k,'at',a1,b1, (q[i][F[i][a1]].mean(0)*1000).round(1))
 def near(i,j):return min([float(t[j].find_nearest(x.tolist())[3]*1000),*list(map(float,x*1000))]for x in q[i]if x[2]>1.3)
 near_skin={i:near(i,972)for i in (937,938,939,940,943,974)}
 side=[]
 for s in [1,-1]:
  y=G[37,1]
  c=cut(q[937].astype(float)*1000,F[937],y,1)
  c=c[c[:,:,0].mean(axis=1)*s>0]
  b=cut(q[972].astype(float)*1000,F[972],y,1)
  side.append(dict(width=float(np.ptp(c[:,:,0])),height=float(np.ptp(c[:,:,2])),gap=float(min(line(c,135*s))-max(line(b,135*s))),rim=float(np.ptp(line(c,s*(np.max(c[:,:,0]*s)-5.))))))
 print(a,'width/h/gap/rim',np.round([list(i.values())for i in side],2).tolist(),'near',np.round([v[0]for v in near_skin.values()],2).tolist(),'new',new,'changes',change,'angle',{i:round(v['max_angle'],1) for i,v in stats.items() if v['max_angle']>5},flush=True)
 front={}
 for angle in [0,15,30,45,60]:
  cp=q[937].astype(float)*1000.
  cp[:,1]-=G[37,1]
  u=np.radians(angle);c,s=np.cos(u),np.sin(u)
  cp[:,:2]=cp[:,:2]@np.array([[c,s],[-s,c]])
  l=cut(cp,F[937],0,1)
  l=l[l[:,:,0].mean(1)>0]
  front[angle]={'width':float(np.ptp(l[:,:,0])),'height':float(np.ptp(l[:,:,2]))}
 # Duplicated UV vertices remain coincident across every affected cloth panel.
 pts={}
 for i in alter:
  for p0,p1 in zip(ref[i],q[i]):
   key=tuple(p0)
   if key in pts:assert tuple(p1)==pts[key]
   else:pts[key]=tuple(p1)
 assert not new
 assert not any(v['flipped'] for v in stats.values())
 assert all(i not in (972,1001) and j not in (972,1001) for i,j in h)
 assert all(np.array_equal(q[i][P[i][:,2]<1321],ref[i][P[i][:,2]<1321])for i in (937,938,939,940,943,974))
 assert np.array_equal(q[937][P[937][:,1]>=93],ref[937][P[937][:,1]>=93])
 return dict(front=front,side=side,modified_triangle_contacts={str(k):[len(H0.get(k,set())-h.get(k,set())),len(h.get(k,set())-H0.get(k,set()))] for k in set(h)|set(H0) if h.get(k)!=H0.get(k)},near=near_skin,contacts={str(k):len(v)for k,v in h.items()},new={str(k):v for k,v in new.items()},change=change,stats=stats)
if __name__=='__main__':
 report=dict(units='mm',Y=G[37,1],joined=len(B['joined']),patch_anchors=len(B['anchors974']),contact_pairs=len(pairs),shoulder_F2=sha(L.base),hybrid_G0=sha(src_file),variants={})
 report['variants']['G0']=run(0.)
 for name,a in L.params.items():
  p=D23/(name+'.npz')
  with np.load(p)as data:
   for i,v in L.make(a).items():assert np.array_equal(v,data[f'Game_{i:04d}'])
  trial=run(a)
  trial['sha256']=sha(p)
  report['variants'][name]=trial
 target=D23/'audit.json'
 if '--save' in sys.argv:
  with target.open('x',encoding='utf8')as out:json.dump(report,out,indent=2)
 else:
  prev=json.loads(target.read_bytes())
  for k,v in report['variants'].items():
   assert prev['variants'][k].get('sha256')==v.get('sha256')
   assert prev['variants'][k]['contacts']==v['contacts']
 print('Lapel tests passed.')

