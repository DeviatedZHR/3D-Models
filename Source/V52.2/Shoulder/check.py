import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from support import *
from mathutils.bvhtree import BVHTree
from itertools import combinations_with_replacement
def tree(i,q):return BVHTree.FromPolygons(q[i].tolist(),F[i].tolist(),all_triangles=True)
def hits(i,j,T,q):
 pairs=T[i].overlap(T[j])
 if i!=j:return set(pairs)
 pairs=np.array([(x,y) for x,y in pairs if x<y],int).reshape(-1,2)
 if not len(pairs):return set()
 a,b=pairs.T
 A=q[i][F[i]]
 d=A[a,:,None,:]-A[b,None,:,:]
 return set(map(tuple,pairs[np.min((d*d).sum(3),axis=(1,2))>4e-12].tolist()))
ref=make(0.,0.)
oth={i:tree(i,ref)for i in ref if i not in alter}
pairs=[(i,j)for i,j in combinations_with_replacement(sorted(ref),2)if i in alter or j in alter]
def build(q):
 t={**oth,**{i:tree(i,q)for i in alter}}
 h={k:H for k in pairs if (H:=hits(*k,t,q))}
 return t,h
T0,H0=build(ref)
def contact_report(q,name,dress=True):
 diffs={}
 for i in [972,1001]:
  if i==972:path=D.parent/'Body'/(name+'.npz')
  else:path=D.parent/'White'/(name+'.npz')
  if name=='S2':continue
  if i==1001 and not dress:continue
  if not path.is_file():raise FileNotFoundError(path)
  with np.load(path)as part:
   if i==972:q[i]=part['Game_0972']
   else:q[i]=part['Dress_p'];F[i]=part['Dress_f']
  oth[i]=tree(i,q)
  diffs[path.relative_to(D.parent).as_posix()]=sha(path)
 t,H=build(q)
 changed={}
 for i in alter:
  p=q[i].astype(float)*1000
  def normals(v):
   a,b,c=v[F[i]].transpose(1,0,2);return np.cross(b-a,c-a)
  n,m=normals(P[i]),normals(p)
  d=np.linalg.norm(n,axis=1);e=np.linalg.norm(m,axis=1);mask=d>.01
  ang=np.degrees(np.arccos(np.clip(np.sum(n[mask]*m[mask],axis=1)/(d[mask]*e[mask]),-1.,1.)))
  r=e[mask]/d[mask];delta=np.linalg.norm(P[i]-p,axis=1)
  changed[str(i)]={'vertices':int((delta>1e-4).sum()),'max_drop':float(delta.max()),'max_angle_deg_above_0.005mm2':float(ang.max()),'flipped':int((np.sum(n*m,axis=1)<0).sum()),'area_ratio_range_above_0.005mm2':[float(r.min()),float(r.max())]}
 def no_shared_edge(hpairs,vals):
  ret={}
  for (i,j),pairs_ in hpairs.items():
   def solid(a,b):return len(set(map(tuple,vals[i][F[i][a]])) & set(map(tuple,vals[j][F[j][b]])))<2
   ret[i,j]=set((a,b)for a,b in pairs_ if solid(a,b))
  return ret
 def npair(s):return {f'{i:04d}-{j:04d}':len(v)for (i,j),v in s.items()if v}
 checks={f'{i:04d}-{j:04d}':{'S2':len(H0.get(k,set())),'current':len(H.get(k,set())),'added':len(H.get(k,set())-H0.get(k,set()))}for k in pairs if H.get(k,set())!=H0.get(k,set())for i,j in [k]}
 new={k:v for k,v in H.items()if k not in H0}
 blocking=[k for k,v in H.items() if 972 in k or 1001 in k]
 near={str(i):min([float(t[972].find_nearest(x.tolist())[3]*1000),*list(map(float,x*1000))]for x in q[i]if x[2]>1.3)for i in [937,938,939,940,943,974]}
 bb=cut(q[972].astype(float)*1000,F[972],G[37,1],1)
 ll=cut(q[937].astype(float)*1000,F[937],G[37,1],1)
 across={}
 for x in [-140,-135,-130,130,135,140]:
  z=line(ll,x)[0];a=[float(z-line(bb,x)[-1]),float(t[972].find_nearest([x*.001,G[37,1]*.001,z*.001])[3]*1000)]
  across[str(x)]=a
 widths=np.concatenate([cut(q[i].astype(float)*1000,F[i],G[37,2])[:,:,0].ravel()for i in [938,939]])
 sleeve={}
 for j,i in [(37,938),(64,939)]:
  u=G[j+2]-G[j];u/=np.linalg.norm(u);n=np.array([-u[2],0,u[0]])*np.sign(u[0]);n/=np.linalg.norm(n)
  def cast(idx,d):
   loc=(G[j]+u*d)*.001
   h=t[idx].ray_cast(loc.tolist(),n.tolist())
   return float(h[3]*1000)
  sleeve[str(i)]={str(d):cast(i,d)-cast(972,d)for d in [30,45,60]}
 for i,j,m,n in B['joined']:assert np.array_equal(q[i][j],q[m][n])
 for j,m,n in B['anchors974']:assert np.array_equal(q[974][j],q[m][n])
 return {'name':name,'input':diffs,'deformations':changed,'collisions':npair(H),'excluding_welded_edges':npair(no_shared_edge(H,q)),'compared_to_S2':checks,'new_pairs':npair(new),'cloth_body_intersections':blocking,'near_skin_above_1300':near,'shoulder_section':across,'sleeve_width':float(np.ptp(widths)),'sleeve_gaps':sleeve}
def run(args,mode):
 report={}
 for name,params in args.items():
  q=make(*params)
  rec=contact_report(q,name)
  rec['params']=params
  print(name,'wd',round(rec['sleeve_width'],2),'fall',np.round(list(rec['shoulder_section'].values()),1).T.tolist(),'sleeve',np.round([s['45']for s in rec['sleeve_gaps'].values()],1),'nearest',np.round(rec['near_skin_above_1300']['937'],2),'changes',rec['compared_to_S2'],'flipped',{i:v['flipped']for i,v in rec['deformations'].items()if v['flipped']},flush=True)
  if name!='S2':
   assert not (rec['new_pairs']or rec['cloth_body_intersections'])
   assert all(not v['flipped']for v in rec['deformations'].values())
   assert all(v<=report['S2']['excluding_welded_edges'].get(k,0) for k,v in rec['excluding_welded_edges'].items())
   if mode=='save':save(name,*params)
   f=D/(name+'.npz')
   with np.load(f)as data:
    assert set(data.files)=={f'Game_{i:04d}'for i in alter}
    for i in alter:
     x=data[f'Game_{i:04d}']
     assert np.max(np.abs(q[i]-x))<2e-7
   rec['sha256']=sha(f)
   if mode!='save':
    old=json.loads((D/'audit.json').read_bytes())['variants'][name]
    assert old['sha256']==rec['sha256'] and old['input']==rec['input']
    assert abs(old['sleeve_width']-rec['sleeve_width'])<.001
  report[name]=rec
 if mode=='save':(D/'audit.json').write_text(json.dumps(dict(source=sha(src),units='mm',body_guide='E2 shoulder at X=108.781, Y=18.166, Z=1340.573 mm. shoulder_section[X] values are Z separation and shortest distance from lower 0937 to body at Y=18.166 mm. sleeve_gaps sampled in XZ outward radial direction normal to the 3D shoulder-elbow axis.',pairs=len(pairs),joined=len(B['joined']),patch_anchors=len(B['anchors974']),variants=report),indent=2),'utf8')
params={'S2':(0,0),'F1':(17.5,6,90,168),'F2':(15,5.5,96,165),'F3':(13.5,5,100,164)}
if __name__=='__main__':
 run(params,sys.argv[-1]);print('V52.2 shoulder check OK',len(pairs),'pairs')

