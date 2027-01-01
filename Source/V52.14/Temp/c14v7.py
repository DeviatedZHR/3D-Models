"""A3. Actual administrator triangular sleeve patches, graded along the U1 upper arm
and subdivided while keeping U1 vertex slots, cuffs, shoulder seams and all pose keys.
No donor textures. Only reference material group 10."""
from core14 import *
import bmesh
from mathutils import Vector
from sleeve13 import chart,smooth,length,coords

def boundaries(f):
 e=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
 e,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
 graph={}
 for i,j in e[c==1]:
  graph.setdefault(i,set()).add(j);graph.setdefault(j,set()).add(i)
 ans=[]
 while graph:
  i=next(iter(graph));ring=[i];p=-1
  while True:
   h=graph.pop(i);assert len(h)==2,(i,h)
   p,i=i,next(j for j in h if j!=p)
   if i==ring[0]:break
   ring.append(i)
  ans.append(np.array(ring))
 return ans

def donor(sg):
 d=np.load(D.parent/'V52.13/Temp/refsD.npz');b=np.load(D.parent/'V52.9/Temp/ref/D.npz')
 side='左' if sg==1 else '右';arm=b['n'].tolist().index(side+'腕')
 par=b['parents']
 def inarm(i):
  while i>=0:
   if i==arm:return True
   i=par[i]
  return False
 f=d['f'];v=d['v'][0].astype('d');p=v-np.array([sg*.835,0.,2.3006])
 a,x,y,R=chart(p,sg)
 w=(np.array([inarm(i)for i in range(len(par))])[b['ids']]*b['ws']).sum(1)
 z=a[f].mean(1)
 pick=(d['part'][f]==10).all(1)&(w[f].mean(1)>.45)&(z>147)&(z<246)
 # Weld PMX UV and normal splits only inside the donor.
 source=np.flatnonzero(pick)
 _,orig,inv=np.unique(np.round(np.column_stack((x,y,a))[f[pick]].reshape(-1,3),2),axis=0,return_index=True,return_inverse=True)
 orig=f[pick].ravel()[orig];f=inv.reshape(-1,3)
 linked={}
 for i,t in enumerate(f):
  for j in t:linked.setdefault(j,[]).append(i)
 ok=set();queue=[np.abs(a[orig][f].mean(1)-200).argmin()]
 while queue:
  i=queue.pop()
  if i in ok:continue
  ok.add(i)
  for j in f[i]:queue.extend(linked[j])
 ids0=np.array(sorted(ok));src=source[ids0]
 ii,f=np.unique(f[ids0],return_inverse=True);f=f.reshape(-1,3);orig=orig[ii]
 assert len(boundaries(f))==2
 return p[orig],f,src,orig

def divide(p,f,target):
 # Longest edge bisection, conforming on both sides of the edge.
 src=[(int(i),-1) for i in range(len(p))]
 while len(p)<target:
  e=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
  e,inv,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True,return_inverse=True)
  areas=length(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]))
  weight=np.full(len(e),np.inf);np.minimum.at(weight,inv.reshape(-1),np.tile(areas,3))
  cand=e[c==2]
  a,b=cand[np.argmax(length(p[cand[:,0]]-p[cand[:,1]])*np.sqrt(weight[c==2]))]
  mask=(f==a).any(1)&(f==b).any(1);t=f[mask];l=t.copy();r=t.copy();l[l==a]=len(p);r[r==b]=len(p)
  src.append((int(a),int(b)));p=np.vstack((p,(p[a]+p[b])*.5));f=np.vstack((f[~mask],l,r))
 return p,f,src

def ring_bridge(p,a,b):
 # Least cumulative squared bridge width between two cyclic rings.
 start=np.argmin(((p[a,None]-p[b][None])**2).sum(2))
 i,j=divmod(start,len(b));a=np.roll(a,-i);b=np.roll(b,-j)
 def go(a,b):
  a=np.r_[a,a[0]];b=np.r_[b,b[0]]
  w=((p[a,None]-p[b][None])**2).sum(2)
  prev={}
  for i in range(len(a)):
   for j in range(len(b)):
    if i+j==0:continue
    if j==0 or (i>0 and w[i-1,j]<w[i,j-1]):w[i,j]+=w[i-1,j];prev[i,j]=(i-1,j,[a[i-1],a[i],b[j]])
    else:w[i,j]+=w[i,j-1];prev[i,j]=(i,j-1,[a[i],b[j],b[j-1]])
  score=w[-1,-1];f=[]
  while i+j:
   i,j,t=prev[i,j];f.append(t)
  return score,f
 return np.asarray(min([go(a,b),go(a,np.roll(b[::-1],1))],key=lambda q:q[0])[1])

def adjust(p,sg,n):
 l,x,y,R=chart(p,sg)
 if n in ('0938','0939'):
  w=smooth((l-100.)/72.)
  w*=smooth((282.-l)/28.)
  # Flared bias, retain original cuff closure.
  v=smooth((l-224.)/50.)*smooth((377.-l)/46.)
  dx=-(4.+4.*smooth((9.-x)/52.))*w-.098*v*x
  dy=(1.5-.175*(y+6.)*v)*w
  return dx[:,None]*R[1]+dy[:,None]*R[2]
 return np.zeros_like(p)

def graft(o,sg):
 m=o.data;N=len(m.vertices);p=coords(m.vertices)
 l,x,y,R=chart(p,sg)
 bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.verts.index_update()
 faces=list(bm.faces)
 rm=[f for f in faces if 110.<np.mean([l[v.index]for v in f.verts])<270.]
 vv=lambda f:[v.index for v in f.verts]
 ii=np.unique(np.round(p,2),axis=0,return_inverse=True)[1].ravel()
 ff=np.asarray([[vv(f)[0],vv(f)[i],vv(f)[i+1]]for f in rm for i in range(1,len(f.verts)-1)])
 rings=[r for r in boundaries(ii[ff])if len(r)>8];assert len(rings)==2
 for f in rm:bm.faces.remove(f)
 for e in list(bm.edges):
  if not e.link_faces:bm.edges.remove(e)
 free=np.array([v.index for v in bm.verts if not v.link_faces])
 fixed=np.array([v.index for v in bm.verts if v.link_faces])
 print('A3 free',len(free),flush=True)
 co=p+adjust(p,sg,'0938'if sg>0 else '0939')
 anchors=np.array([item.value for item in m.attributes['pin50_2'].data])
 co[anchors!=0]=p[anchors!=0]
 assert not np.any(anchors[free])
 old={ii[i]:i for i in fixed};edge=[np.array([old[j] for j in r])for r in rings]
 edge.sort(key=lambda a:l[a].mean())
 raw,ft,source,orig=donor(sg)
 orig_count=len(raw)
 patch,ft,insert=divide(raw,ft,len(free));fr=free[ft]
 co[free]=patch
 l0,x0,y0,R=chart(co,sg)
 dx=smooth((l0-74)/27)*smooth((190-l0)/40)*smooth((x0-12)/18)*smooth((46-abs(y0-13))/22)*6.
 dx-=smooth((l0-221)/38)*smooth((354-l0)/37)*smooth((-x0-13)/26)*5.
 if sg<0:dx+=smooth((l0-71)/26)*smooth((175-l0)/31)*smooth((x0-12)/18)*smooth((46-abs(y0-13))/22)*5.
 co+=dx[:,None]*R[1]
 # Flat sewing line under the bicep. Keep duplicate UV margins coincident.
 seam_mask=np.isin(ii,ii[edge[0]])
 co[seam_mask]+=R[0]*(.85*(110-l0[seam_mask]))[:,None]
 co+=R[2]*(smooth((l0-66)/30)*smooth((186-l0)/32)*smooth((x0+8)/18)*smooth((y0-12)/14)*3.)[:,None]
 new=sorted(boundaries(fr),key=lambda a:chart(co[a],sg)[0].mean())
 bridges=[ring_bridge(co,r,s)for r,s in zip(edge,new)]
 allf=np.vstack((fr,*bridges))
 # Transfer original U1 deformation space by local partition of unity.
 dist=length(patch[:,None,:]-p[free][None,:,:])
 near=free[np.argpartition(dist,6,axis=1)[:,:6]]
 d=length(patch[:,None]-p[near])
 w=1./(d**2+12.)
 w/=w.sum(1)[:,None]
 mix=lambda z:np.einsum('ij,ijk->ik',w,z[near])
 verts=list(bm.verts)
 weights=np.zeros((N,len(o.vertex_groups)))
 for v in m.vertices:
  for item in v.groups:weights[v.index,item.group]=item.weight
 groups=mix(weights);deform=bm.verts.layers.deform.active
 for i,g in zip(free,groups):
  dv=verts[i][deform];dv.clear()
  for j in np.where(g>.0001)[0]:dv[int(j)]=float(g[j])
 # Transfer U1 UV charts while keeping the reference topology.
 uv={}
 for lyr in m.uv_layers:
  vals=np.zeros((N,2))
  for loop,point in zip(m.loops,lyr.data):vals[loop.vertex_index]=point.uv
  vals[free]=mix(vals);uv[lyr.name]=vals
 local=chart(co,sg)
 X,Y,Z=local[1],local[2],local[0]
 for a,b,c in allf:
  normal=np.cross(co[b]-co[a],co[c]-co[a])
  radial=(R[1]*(X[a]+X[b]+X[c]+27.)+R[2]*(Y[a]+Y[b]+Y[c]))
  if normal@radial<0:b,c=c,b
  face=bm.faces.new((verts[a],verts[b],verts[c]));face.smooth=True
  for name,vals in uv.items():
   layer=bm.loops.layers.uv[name]
   for loop in face.loops:loop[layer].uv=vals[loop.vert.index]
 keys={k.name:coords(k.data)for k in m.shape_keys.key_blocks}
 bm.normal_update();bm.to_mesh(m);bm.free()
 for k in m.shape_keys.key_blocks:
  v=keys[k.name]-p
  if k.name=='V523_RelaxFit':
   v*=1.-.55*smooth((l-90.)/62.)[:,None]*smooth((273.-l)/24.)[:,None]
  v[free]=mix(v)
  k.data.foreach_set('co',np.ascontiguousarray((co+v)*.001,'f').ravel())
 m.vertices.foreach_set('co',np.ascontiguousarray(co*.001,'f').ravel());m.shape_keys.update_tag();m.update()
 return dict(source_triangle_ids=source.tolist(),source_vertices=orig.tolist(),u1_slots=free.tolist(),subdivision_sources=insert,patch_tris=len(ft),transition_triangles=sum(map(len,bridges)))

def apply(sc,ob):
 activate(sc,0)
 ans={n:graft(ob[n],sg)for n,sg in [('0938',1),('0939',-1)]}

 from sleeve12 import points,mesh,spin,normalize
 activate(sc,120);arm=rigof(sc)
 for n,sg in [('0938',1),('0939',-1)]:
  info=ans[n];o=ob[n];m=o.data;free=np.array(info['u1_slots']);q=points(mesh(o))[free]
  l,x,y,R=chart(points(m)[free],sg)
  side='L' if sg==1 else 'R'
  h,e,w=[np.array(arm.pose.bones['DEF-'+b+'.'+side].head)*1000 for b in ('UpperArm_1','Forearm_1','Wrist')]
  u=normalize(h-e);v=normalize(w-e)
  ref=np.stack([normalize(v-u),normalize(v+u),sg*normalize(np.cross(u,v))])
  loc=np.stack([(l-205)*.185+2.,76.+.0049*(l-205)**2-.015*x*x,x*.99+1.],axis=1)
  delta=(e+loc@ref-q)*(smooth((l-139)/27)*smooth((253-l)/17)*smooth((-9-y)/19))[:,None]
  M=spin(arm,o)[free];Mt=M.transpose((0,2,1))
  iv=np.linalg.inv(Mt@M+np.eye(3)*.0001)@Mt
  key=next(k for k in m.shape_keys.key_blocks if '肘窝' in k.name and 'V5212'in k.name)
  print(n,key.name,key.value,'elbow',length(delta).max(),flush=True)
  a=coords(key.data);a[free]+=np.einsum('ijk,ik->ij',iv,delta)
  key.data.foreach_set('co',np.ascontiguousarray(a*.001,'f').ravel())
  m.shape_keys.update_tag();m.update()
 activate(sc,0)
 return ans
