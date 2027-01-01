"""Position-only connectivity and regional weight aggregates, no source geometry or reference vertex weights written."""
from pathlib import Path
import bpy,json,collections,itertools,hashlib
import numpy as np
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent
def components(n,f):
  parent=list(range(n))
  def root(i):
    while parent[i]!=i:
     parent[i]=parent[parent[i]];i=parent[i]
    return i
  for face in f:
    a=root(face[0])
    for b in face[1:]:parent[root(b)]=a
  sets=collections.defaultdict(list)
  for i,face in enumerate(f):sets[root(face[0])].append(i)
  return sorted(sets.values(),key=lambda q:-len(q))
def weld(V,F,tol):
  tree=KDTree(len(V))
  for j,v in enumerate(V):tree.insert(v,j)
  tree.balance()
  inv=np.arange(len(V));joined=[]
  for j,v in enumerate(V):
    for _,k,dist in tree.find_range(v,tol):
      if k<j:inv[j]=min(inv[j],inv[k]);joined.append((k,j))
  tri=inv[F]
  return tri,components(len(inv),tri),inv,np.array(joined)
def weight_stats(ids,groups,W):
  if len(ids)==0:return None
  x=W[ids]
  mean=x.mean(0);ix=np.argsort(-mean)
  return dict(n=len(ids),mean={groups[u]:round(float(mean[u]),5) for u in ix if mean[u]>.0001},multibone=int(((x>.005).sum(1)>1).sum()),maxbones=int((x>.0001).sum(1).max()),mean_dominant=round(float(x.max(1).mean()),4))
def calc(V,F,tri,inv,joined,c,W,groups,A,region):
  raw=np.unique(F[c]);ids=np.unique(tri[c]);L=V[ids];T=tri[c]
  ed=np.sort(np.stack([T.ravel(),np.roll(T,1,1).ravel()],axis=1),1);e,n=np.unique(ed,axis=0,return_counts=True)
  edge=e[n==1]
  bc=components(len(V),edge)
  rawset=set(raw)
  crit=np.array([i for i in joined if i[0] in rawset and i[1] in rawset]) if len(joined) else []
  sub=np.abs(W[crit[:,0]]-W[crit[:,1]]).max(1) if len(crit) else np.array([])
  stats=dict(polygons=len(c),raw_vertices=len(raw),vertices=len(ids),bounds_mm=(L.min(0).round(2).tolist()+L.max(0).round(2).tolist()),edges=len(e),boundary_edges=int((n==1).sum()),boundary_components=[len(q)for q in bc],nonmanifold=int((n>2).sum()),euler=int(len(ids)-len(e)+len(c)),seam_pairs=len(sub),seam_max_weight_delta=float(sub.max())if len(sub)else 0.,seam_diff_1pct=int((sub>.01).sum()),weights=weight_stats(ids,groups,W),sections=[],slices=[])
  stats['raw_polygons']=list(map(len,components(len(V),F[c])))
  stats['rims']=[dict(edges=len(q),zmm=np.round([V[edge[q],2].min(),V[edge[q],2].max()],1).tolist()) for q in bc]
  for z in np.arange(np.ceil(L[:,2].min()/10)*10,L[:,2].max(),10.):
    ids1=ids[(abs(L[:,2]-z)<5)&(L[:,0]>0)]
    E=e[((V[e[:,0],2]<z)!=(V[e[:,1],2]<z))]
    # Each straddling triangle crosses two edges. Count independent section components by linkage of these edges.
    segs=[]
    for f in T[(V[T][:,:,2].min(1)<z)&(V[T][:,:,2].max(1)>=z)]:
      pair=[int(min(i,j)*len(V)+max(i,j))for i,j in zip(f,np.roll(f,1))if (V[i,2]<z)!=(V[j,2]<z)]
      segs.append(pair)
    if not segs:continue
    flats,ei=np.unique(np.array(segs).ravel(),return_inverse=True)
    cc=components(len(flats),ei.reshape(-1,2))
    stats['sections'].append(dict(z=int(z),loop_segments=list(map(len,cc)),positive_half=weight_stats(ids1,groups,W)))
  parts=['Thigh_1.L','Knee_1.L','Foot.L'] if region=='leg'else ['UpperArm_1.L','Forearm_1.L','Wrist.L']
  for g in parts:
    if 'DEF-'+g not in A.data.bones:continue
    joint=A.data.bones['DEF-'+g];origin=1000*np.array(A.matrix_world@joint.head_local,dtype=float);tail=1000*np.array(A.matrix_world@joint.tail_local,dtype=float)
    d=tail-origin;d/=np.linalg.norm(d)
    off=(L-origin)@d;rad=np.linalg.norm(L-origin-off[:,None]*d,axis=1)
    bands=[]
    for k in np.arange(-90,91,20):
      inside=ids[(off>=k-10)&(off<k+10)&(rad<116)&(L[:,0]>=0.)]
      q=weight_stats(inside,groups,W)
      if q:bands.append(dict(offset_mm=int(k),**q))
    stats['slices'].append(dict(joint=g,center_z=round(origin[2],2),bands=bands))
  return stats
out={}
for model,labels in [('Endministrator-F',['S_actor_endminf_cloth_01_lod0']),('Perlica',['S_actor_pelica_body_01_lod0','S_actor_pelica_cloth_04_lod0'])]:
 src=P.parents[1]/'References'/(model+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 for key in labels:
  o=bpy.data.objects[key];m=o.data;A=o.find_armature();mm=o.matrix_world
  V=1000*np.array([mm@v.co for v in m.vertices],dtype=float);F=np.array([tuple(t.vertices)for t in m.polygons],dtype=int)
  groups=[g.name for g in o.vertex_groups]
  W=np.zeros((len(V),len(groups)),float)
  for v in m.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
  record=out[key]=dict(raw_components=len(components(len(V),F)),tolerance_mm={})
  for tol in [.0001,.001,.01,.05,.1]:
    tri,C,inv,J=weld(V,F,tol);counts=list(map(len,C[:7]))
    print(key,tol,len(C),counts,flush=True)
    record['tolerance_mm'][str(tol)]=dict(n_components=len(C),largest=counts)
    if abs(tol-.001)<1e-8:
     for c in C:
      if len(c)not in [1722,1676,2820]:continue
      rec=calc(V,F,tri,inv,J,c,W,groups,A,'arm' if 'body' in key else 'leg')
      print('region',len(c),rec['bounds_mm'],rec['boundary_components'],rec['seam_max_weight_delta'],flush=True)
      rec['materials']=dict(collections.Counter(m.materials[m.polygons[i].material_index].name for i in c))
      record[str(len(c))]=rec
  (P/'sections.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')

