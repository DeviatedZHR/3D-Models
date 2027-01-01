import bpy,sys,json,re,hashlib,numpy as np,collections
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from survey import src,cons,drivers,jwrite
def gather(tag):
 bpy.ops.wm.open_mainfile(filepath=str(src[tag]),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
 D=dict(parts={},wl={},defms={},rigs={},gn={},constraints=[],units=s.unit_settings.scale_length)
 for a in sorted((o for o in s.objects if o.type=='ARMATURE'),key=lambda x:len(x.pose.bones),reverse=True):
  D['rigs'][a.name]=dict(n=len(a.pose.bones),deform=sum(b.bone.use_deform for b in a.pose.bones),drv=len(drivers(a)),cnt=sum(len(b.constraints)for b in a.pose.bones),bb={b.name:b.bone.bbone_segments for b in a.pose.bones if b.bone.bbone_segments>1})
 for key in D['rigs']:D['defms'][key]=[]
 for o in s.objects:
  if o.type!='MESH' or o.name.startswith('WGT')or '_lod5' in o.name:continue
  mesh=o.data;N=len(mesh.vertices);Q=1e3*s.unit_settings.scale_length
  M=[(i.object,i.vertex_group)for i in o.modifiers if i.type=='ARMATURE' and i.show_viewport and i.object]
  if o.name.startswith('S_actor'):
   for i in o.modifiers:
    if i.type=='NODES' and i.node_group:
     g=i.node_group
     D['gn'].setdefault(g.name,dict(ops=[(n.type,n.name,n.label,[(k.name,k.default_value)for k in n.inputs if k.name=='Name'and hasattr(k,'default_value')]) for n in g.nodes],drv=drivers(g),objects=[]))['objects'].append(o.name)
  if not M:continue
  labels=[g.name for g in o.vertex_groups]
  mapping={g.name:[(a.name,a.pose.bones[g.name].bone) for a,mask in M if g.name in a.pose.bones and a.pose.bones[g.name].bone.use_deform]for g in o.vertex_groups}
  W=np.zeros((N,len(labels)),dtype='f')
  for i,v in enumerate(mesh.vertices):
   for g in v.groups:
    if g.weight>.00001 and mapping[labels[g.group]]:W[i,g.group]=g.weight
  idx=np.flatnonzero(W.max(axis=0)>0)if N else []
  if not len(idx):continue
  C=[labels[k]for k in idx];W=W[:,idx];W/=np.maximum(.0001,W.sum(1))[:,None]
  for g in C:
   for rig,b in mapping[g]:
    if g not in D['defms'][rig]:D['defms'][rig].append(g)
  X=np.empty((N,3),'f');mesh.vertices.foreach_get('co',X.ravel())
  mat=np.array(o.matrix_world);X=Q*(X@mat[:3,:3].T+mat[:3,3])
  inf=np.sum(W>1.e-5,1)
  D['wl'][o.name]=dict(n=N,groups=C,mod=[(a.name,m)for a,m in M],weights=[[n,round(float(w.sum()),1),int((w>.00001).sum()),int((w>.5).sum()),round(float(w.max()),4)]for n,w in zip(C,W.T)],counts=np.bincount(inf).tolist(),err4=round(float(np.sort(W,axis=1)[:,:-4].sum(1).max()),4))
  if tag=='E':continue
  for name,prefix in [('hair','DEF-hair'),('skirt','DEF-qunbai'),('hem','DEF-yibai'),('cape','DEF-clothes_pifeng'),('sleeve','DEF-sleeve'),('spring','DEF-clothes_spring'),('ribbon','DEF-clothes_ribbon'),('cuff','DEF-xiuko'),('jacket','DEF-xiuzi'),('strap','DEF-piaodai')]:
   sub=np.array([g.startswith(prefix) for g in C])
   if not sub.any():continue
   if name=='hair' and 'hair_01_lod0'not in o.name:continue
   S=W[:,sub].sum(1)
   def chain(g):
    a,b=mapping[g][0];z=[];b=b.parent
    while b:
     if ('DEF-'+b.name)in C or b.name==g[4:]:z.append(b.name)
     else:break
     b=b.parent
    return z
   groups=collections.defaultdict(list)
   for k in np.where(sub)[0]:
    z=chain(C[k]);groups[z[-1]if z else C[k]].append((len(z),k))
   R={}
   for label,entries in groups.items():
    order=[k for _,k in sorted(entries)]
    def endpoints(g):
     a,b=mapping[g][0];P=s.objects[a];return np.array([tuple(P.matrix_world@x)for x in (b.head_local,b.tail_local)])*Q
    BS=[endpoints(C[k])for k in order]
    lens=np.array([np.linalg.norm(t[1]-t[0])for t in BS]);R0=BS[0][0];T=BS[-1][1];L=np.linalg.norm(T-R0)
    u=W[:,order].sum(1)
    loc=(X-R0)@(T-R0)/max(1.,L*L);sel=(u>0)&(u>S*.49)
    val=[]
    for i in range(3):
     active=sel&(loc>=(-10. if i==0 else i/3))&(loc<=(10. if i==2 else(i+1)/3))
     val.append([int(active.sum()),round(float(np.mean(S[active])),4) if active.any()else None,round(float(np.mean(W[active][:,order[-1]])),4)if active.any()else None])
    R[label]=dict(bones=[C[k]for k in order],root=R0.round(1).tolist(),end=T.round(1).tolist(),length=lens.round(1).tolist(),L=round(float(lens.sum()),1),parts=val)
   D['parts'][name+' | '+o.name]=dict(n=int(sub.sum()),anchors=[int(q.sum()) for q in [(S<.05),((S>=.05)&(S<.95)),S>=.95]],chains=R)
 jwrite('weights'+tag,D)
for k in 'PFSE':gather(k)

