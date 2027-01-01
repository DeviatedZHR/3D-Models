"""V52.12 skirt rebuild. Supports remain four B3 drape bones, all units mm."""
import bpy,bmesh,numpy as np
BONES=['Drape_946_'+str(i)+'_1' for i in (5,4,1,2)]
def xyz(m):
 p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());return p.astype('d')*1000.
def ease(x):
 u=np.clip(x,0.,1.);return u*u*(3.-2.*u)
def groups(o,names):
 return [o.vertex_groups.get(b) or o.vertex_groups.new(name=b) for b in names]
def read(o):
 n=[g.name for g in o.vertex_groups];w=np.zeros((len(o.data.vertices),len(n)))
 for v in o.data.vertices:
  for g in v.groups:w[v.index,g.group]=g.weight
 return n,w
def write(o,w,mask=None,fresh=False):
 layers=list(o.vertex_groups)
 ii=np.flatnonzero(mask).tolist() if mask is not None else list(range(len(w)))
 if not fresh:
  for g in layers:g.remove(ii)
 w[w<.000005]=0.
 w=w/np.maximum(w.sum(1)[:,None],1.e-14)
 for i in ii:
  for j in np.nonzero(w[i])[0]:layers[j].add([i],float(w[i,j]),'REPLACE')
 o.data.update()
def lock_diagonals(o):
 t=o.modifiers.new('V52.12 · 固定裁片对角线','TRIANGULATE');t.quad_method='FIXED'
 o.modifiers.move(len(o.modifiers)-1,0)
def pair_quads(o):
 # Rotate loops onto the original triangles' shared diagonal, preserving both UV maps.
 m=o.data;bm=bmesh.new();bm.from_mesh(m);bm.verts.index_update()
 old={tuple(sorted(v.index for v in e.verts)) for e in bm.edges}
 bmesh.ops.join_triangles(bm,faces=[f for f in bm.faces if len(m.vertices)!=3339 or not any(v.index==1941 for v in f.verts)],cmp_uvs=True,cmp_seam=True,cmp_sharp=True,cmp_materials=True,angle_face_threshold=.44,angle_shape_threshold=.80)
 uv=[bm.loops.layers.uv[k] for k in bm.loops.layers.uv.keys()]
 q=[f for f in bm.faces if len(f.verts)==4]
 for f in q:
  v=list(f.verts)
  if tuple(sorted((v[0].index,v[2].index))) in old:continue
  loops=[[(l[u].uv[:],l[u].pin_uv)for u in uv] for l in f.loops]
  mat,smooth=f.material_index,f.smooth
  bm.faces.remove(f); nf=bm.faces.new(v[1:]+v[:1]); nf.material_index=mat; nf.smooth=smooth
  for l,vd in zip(nf.loops,loops[1:]+loops[:1]):
   for u,(v,pin) in zip(uv,vd):l[u].uv=v;l[u].pin_uv=pin
 bm.to_mesh(m);bm.free();m.update();lock_diagonals(o)
 return len(q)
def rear(o,cap=.145):
 # Bind the narrow pleat's four superposed walls to a shared rear-side blend.
 # Ease to free motion before reaching the waist, centre back and side seam.
 n,w=read(o);x,y,z=xyz(o.data).T
 alpha=ease((1110-z)/66.)*ease((y-15)/34.)*ease((-x-15)/50.)*ease((168-y)/40.)
 w*=(1.-alpha[:,None])
 w[:,n.index(BONES[1])]+=alpha*cap
 w[:,n.index(BONES[3])]+=alpha*(1.-cap)
 write(o,w,alpha>0)
 return int(np.count_nonzero(alpha))
def trim(o,dz=0,upper=1114):
 groups(o,BONES)
 n,w=read(o);x,y,z=xyz(o.data).T
 a=ease((upper-z)/(upper-1036-dz))
 fx=ease(.5+x/206);fy=ease(.5-y/247)
 mix=np.column_stack([fx*fy,(1.-fx)*fy,fx*(1.-fy),(1.-fx)*(1.-fy)])
 w*=1.-a[:,None]
 w[:,[n.index(b) for b in BONES]]+=mix*a[:,None]
 write(o,w,a>0)
 return int(np.count_nonzero(a))
def panel(o,width,stridex,stridey,sync=1.,adjust=0.):
 # Explicit garment-space regridding. Keep both folds, the first-column piping and last-row trim.
 old=o.data; p=xyz(old); n,w=read(o)
 height=len(p)//(2*width)
 assert len(p)==2*height*width and not old.shape_keys
 def rail(a,anchors,tol):
  # Split each parameter interval at its maximum departure over both shells.
  keep=set(anchors)
  def visit(i,j):
   if j<=i+1:return
   l=np.arange(1,j-i).reshape(-1,1,1,1)/(j-i)
   err=np.linalg.norm(a[i+1:j]-(a[i]+(a[j]-a[i])*l),axis=-1).max(axis=(1,2))
   if err.max()<=tol and j-i<=(4 if width==51 else 2):return
   k=int(i+1+np.argmax(err)) if err.max()>tol else (i+j)//2
   keep.add(k);visit(i,k);visit(k,j)
  for i,j in zip(sorted(keep),sorted(keep)[1:]):visit(i,j)
  return np.array(sorted(keep))
 cube=p.reshape(2,height,width,3)
 ext=np.stack((p.argmin(0),p.argmax(0))).ravel()
 cols=rail(cube.transpose(2,0,1,3),[0,1,width-1,*(ext%width)],stridex)
 rows=rail(cube.transpose(1,0,2,3),[0,height-2,height-1,*((ext//width)%height)],stridey)
 if width==51:rows=np.union1d(rows,np.arange(11,26))
 sel=np.arange(len(p)).reshape((2,height,width))[:,rows,:][:,:,cols].ravel()
 top=sel[:len(sel)//2];k=len(top)
 u=top%width/(width-1.);v=1.-top//width/(height-1.)
 wt=w[sel];pts=p[sel]
 mid=(wt[:k]+wt[k:])*.5
 wt=wt*(1.-sync)+sync*np.concatenate([mid,mid])
 if adjust:
  x,y,z=pts.T
  rear=n.index(BONES[2]);front=n.index(BONES[0])
  r=ease((x-95)/30)*ease((1115-z)/55)*ease((z-965)/75)*adjust*wt[:,rear]
  wt[:,front]+=r;wt[:,rear]-=r
 faces=[];mi=[];uv=[]
 def face(a,m,edge=False):
  faces.append(tuple(a));mi.append(m)
  if edge:
   i,j=a[:2];s,t=x0,x1
   uv.extend([(s,.001),(t,.001),(t,.005),(s,.005)])
  else:
   for i in a:
    j=i%k;uv.append((u[j],v[j]))
 grid=np.arange(k).reshape(len(rows),len(cols))
 for r in range(len(rows)-1):
  for c in range(len(cols)-1):
   i=int(grid[r,c]);j=i+len(cols)
   face([i,j,j+1,i+1],int(c==0 or r==len(rows)-2))
   face([k+i,k+i+1,k+j+1,k+j],2)
 loop=np.concatenate((grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]))
 lengths=np.linalg.norm(pts[loop]-pts[np.roll(loop,-1)],axis=1)
 ts=np.r_[0.,np.cumsum(lengths)]/lengths.sum()
 for i,j,x0,x1 in zip(loop,np.roll(loop,-1),ts[:-1],ts[1:]):
  face([int(i),int(j),int(j+k),int(i+k)],1,True)
 # Prefer the split with fewer sub-10-degree corners. Reuse that cut on the lining.
 idx=np.array(faces)
 def slim(x):
  tri=pts[x[:,[[0,1,2],[0,2,3]]]]
  a,b,c=np.sort(np.linalg.norm(tri-np.roll(tri,1,axis=2),axis=3),axis=2).transpose(2,0,1)
  return ((b*b+c*c-a*a)>1.969615506*b*c).sum(1)
 alt=np.roll(idx,-1,axis=1)
 diff=slim(alt)-slim(idx)
 count=2*(len(rows)-1)*(len(cols)-1)
 both=diff[:count].reshape(-1,2).sum(1)
 diff[:count]=np.repeat(both,2)
 if width==51:
  diff[:]=0
 mask=diff<0
 idx[mask]=alt[mask]
 uv_array=np.asarray(uv).reshape(-1,4,2);uv_array[mask]=np.roll(uv_array[mask],-1,axis=1)
 uv=uv_array.reshape(-1,2);faces=idx.tolist()
 m=bpy.data.meshes.new(o.name+' · V52.12')
 m.from_pydata((pts/1000.).tolist(),[],faces)
 for mat in old.materials:m.materials.append(mat)
 for a,b in old.items():m[a]=b
 for f,t in zip(m.polygons,mi):f.material_index=t;f.use_smooth=True
 layer=m.uv_layers.new(name=old.uv_layers[0].name)
 layer.data.foreach_set('uv',np.array(uv,'f').ravel())
 m.update()
 o.data=m
 # Mesh swap may clear vertex groups if Blender carries group names on the datablock.
 groups(o,n)
 assert [g.name for g in o.vertex_groups]==n
 write(o,wt,fresh=True)
 lock_diagonals(o)
 return dict(before=len(p),after=len(sel),rows=rows.tolist(),cols=cols.tolist(),quads=len(mi),index_from=sel.tolist())
def apply(sc,ob):
 report={}
 from body12 import _base, _set
 ar=next(o for o in sc.objects if o.type=='ARMATURE')
 o=ob['0973'];p=_base(o);x,y,z=p.T
 for side,sign in (('L',1.),('R',-1.)):
  h=sign*x
  w=ease((h+32.)/64.)*ease((186.-h)/40.)*np.exp(-((z-984.)/86.)**2)*ease((0.-y)/85.)
  d=np.zeros_like(p);d[:,1]=21.*w
  _set(o,ar,'内层髋折 '+side,'DEF-Thigh_1.'+side,p,d,'min(1,max(0,(-bend-.57)/.946))')
 report['rear']=rear(ob['Dress'])
 for n in ('Dress','0973'):report[n]=dict(quads=pair_quads(ob[n]))
 for n,s in {'Cascade':(51,.30,.27),'Middle':(45,.30,.27),'Turn':(44,.30,.27)}.items():
  report[n]=panel(ob[n],*s,adjust=-.04 if n=='Cascade' else 0.)
 # Lift the short return of the left fold in hip flexion while retaining the original standing hem.
 o=ob['Cascade'];p=_base(o)
 src=np.asarray(report['Cascade']['index_from'])
 u=src%51;v=(src//51)%65
 a=ease((27.-abs(v-16))/14.)
 d=np.zeros_like(p)
 d[:,2]=a*((u==16).astype(float)-(u==15))*2.25
 d[:,1]=a*(u==16)
 _set(o,ar,'侧叠裙折峰 L','DEF-Thigh_1.L',p,d,'min(1,max(0,(-bend-.12)/.72))')
 for n in ('0952','0953'):report[n]=trim(ob[n],0,1114 if n=='0952' else 1123)
 bpy.context.view_layer.update()
 return report

