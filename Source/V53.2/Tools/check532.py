"""Read-only source and reconstruction integrity checks."""
from pathlib import Path
import sys,hashlib,json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core532 import *
import validate as v8
target=(D/args[0]).resolve() if args else P
def digest(*items):
 h=hashlib.sha256()
 for x in items:
  if isinstance(x,np.ndarray):h.update(x.tobytes())
  else:h.update(json.dumps(x,separators=(',',':'),sort_keys=True,ensure_ascii=False).encode('utf8'))
  h.update(b'\x00')
 return h.hexdigest()
def vec(a,field,dim=1,dt='i'):
 x=np.empty((len(a),dim),dt)
 if len(x):a.foreach_get(field,x.ravel())
 return x
def auditmesh(sc):
 records={}
 for name,o in sorted(ids(sc).items()):
  m=o.data;m.calc_loop_triangles()
  topo=digest(len(m.vertices),vec(m.edges,'vertices',2),vec(m.loops,'vertex_index'),vec(m.loops,'edge_index'),vec(m.polygons,'loop_start'))
  tri=digest(vec(m.loop_triangles,'vertices',3))
  co=digest(vec(m.vertices,'co',3,'f'))
  mats=digest([ma.name if ma else None for ma in m.materials],vec(m.polygons,'material_index'))
  uv=digest([(u.name,u.active_render,u.active,digest(vec(u.data,'uv',2,'f'))) for u in m.uv_layers])
  weights=digest([g.name for g in o.vertex_groups],np.asarray([(v.index,gr.group,gr.weight)for v in m.vertices for gr in v.groups],dtype='<f4'))
  sk=m.shape_keys
  shape=digest([(key.name,key.relative_key.name if key.relative_key else '',key.vertex_group,digest(vec(key.data,'co',3,'f'))) for key in sk.key_blocks]if sk else [])
  records[name]=dict(topo=topo,tri=tri,xyz=co,materials=mats,uv=uv,weights=weights,shape=shape)
 return records
def bones(sc):
 bs=rigof(sc).data.bones
 return {b.name:[b.parent.name if b.parent else '',b.use_connect,b.use_deform,list(b.head_local),list(b.tail_local),np.array(b.matrix_local).tolist()]for b in bs}
def compare(ma,mb):return {k:[n for n in ma if ma[n][k]!=mb[n][k]]for k in next(iter(ma.values()))}
def posed(sc,names):
 dg=C.evaluated_depsgraph_get()
 ob=ids(sc);v={}
 for n in names:
  o=ob[n].evaluated_get(dg);x=vec(o.data.vertices,'co',3,'f');mat=np.array(o.matrix_world,dtype='d')
  v[n]=(x@mat[:3,:3].T+mat[:3,3]).astype('f')
  assert np.isfinite(v[n]).all(),(sc.name,n)
 return v
def bonemat(sc):
 a=rigof(sc).evaluated_get(C.evaluated_depsgraph_get())
 return np.array([b.matrix for b in a.pose.bones],dtype='f')
seamnames=['0937','0938','0939','0940','0943','0974']
def pairs(p):
 out={}
 for i in seamnames[:4]:
  for j in seamnames[4:]:
   distance=np.linalg.norm(p[i][:,None,:]-p[j][None,:,:],axis=2)*1000.
   x,y=np.where(distance<.01)
   out[(i,j)]=(x,y)
 return out
def seamcheck(sc,ref):
 rec={};worst=0.
 for fr in frames:
  activate(sc,fr);p=posed(sc,seamnames)
  row={};count=0
  for (i,j),(x,y) in ref.items():
   delta=np.linalg.norm(p[i][x]-p[j][y],axis=1)*1000.
   mx=float(delta.max());worst=max(worst,mx);count+=int((delta>.01).sum())
   row[i+'_'+j]=round(mx,7)
  rec[str(fr)]={'over_0.01mm':count,'max_mm':max(row.values()),'groups':row}
 return dict(worst_mm=worst,frames=rec)
def packed():
 return {im.name:[hashlib.sha256(f.packed_file.data).hexdigest()for f in im.packed_files] for im in B.images if im.source in ('FILE','TILED')}
def anchors():
 # V44 displacement point clouds are static lookup tables outside the scene.
 return {o.name:dict(count=len(o.data.vertices),geometry_sha=digest(vec(o.data.vertices,'co',3,'f'),np.array(o.matrix_world).tolist()),static=not(o.users_scene or o.parent or o.animation_data or o.data.animation_data or o.data.shape_keys or o.modifiers or o.constraints or o.library))for o in B.objects if o.name.startswith('44 / Game_') and o.name.endswith(' / Δ') and o.type=='MESH'}
def materials(sc):
 mats={m for o in sc.objects if o.type=='MESH' for m in o.data.materials if m and m.node_tree}
 refs=[];bad=[];nodes=[];drivers=[]
 for m in sorted(mats,key=lambda x:x.name):
  nt=m.node_tree
  for node in nt.nodes:
   ob=getattr(node,'object',None)
   if ob:refs.append([m.name,node.name,ob.name])
   if node.type=='TEX_IMAGE':nodes.append([m.name,node.name,node.image.name if node.image else None])
  if not nt.animation_data:continue
  for d in nt.animation_data.drivers:
   row=[m.name,d.data_path,d.driver.type];tgt=[]
   for var in d.driver.variables:
    for t in var.targets:
     value=None
     if t.id and t.data_path:
      try:value=float(t.id.path_resolve(t.data_path))
      except (ValueError,TypeError,AttributeError):pass
     tgt.append([t.id.name if t.id else None,t.data_path,value])
   drivers.append(row+[tgt])
   if not d.driver.is_valid or not d.is_valid or any(v[0] is None or v[2] is None for v in tgt):bad.append(row)
 return dict(materials=len(mats),coordinates=refs,image_nodes=nodes,drivers=drivers,unresolved_drivers=bad)
def inspect(sc,users,allowed):
 local=set(sc.objects);k=sc['trial']
 groups=set();bad=[];links=[];members={};static=set();broken=[];driver_count=0
 def register(obj,c):
  if obj is None:return
  users.setdefault((c,obj.as_pointer()),set()).add(k);members.setdefault(c,set()).add(obj.as_pointer())
 def linked(o,a,desc):
  if a is None:return
  if isinstance(a,bpy.types.Object) and a not in local:
   if desc=='geometry input' and a.name in allowed:
    static.add(a.name)
   else:bad.append([o.name,desc,a.name])
 def tree(o,g):
  if g is None:return
  if g in groups:return
  groups.add(g);register(g,'geometry_groups')
  for node in g.nodes:
   for sock in node.inputs:
    if sock.type!='OBJECT':continue
    a=sock.default_value;linked(o,a,'geometry input')
    if a:links.append([tag(o),tag(a) or a.type])
   if node.type=='GROUP':tree(o,node.node_tree)
 for o in local:
  register(o,'objects');linked(o,o.parent,'parent')
  if o.type in ['ARMATURE','MESH','CAMERA']:register(o.data,o.type.lower())
  sk=o.data.shape_keys if o.type=='MESH' else None
  register(sk,'shape_keys')
  for item in [o,o.data,sk]:
   ad=getattr(item,'animation_data',None)
   if not ad:continue
   register(ad.action,'actions')
   for dr in ad.drivers:
    driver_count+=1
    if not dr.driver.is_valid or not dr.is_valid:broken.append([o.name,dr.data_path,'invalid'])
    for va in dr.driver.variables:
     for t in va.targets:
      linked(o,t.id,'driver')
      if va.type=='SINGLE_PROP':
       try:t.id.path_resolve(t.data_path)
       except (AttributeError,ValueError,TypeError):broken.append([o.name,dr.data_path,va.name])
  for item in [o]+(list(o.pose.bones)if o.type=='ARMATURE'else []):
   for c in item.constraints:
    for prop in ('target','pole_target','space_object'):linked(o,getattr(c,prop,None),'constraint')
    for t in getattr(c,'targets',[]):linked(o,getattr(t,'target',None),'constraint target')
  for m in o.modifiers:
   for prop in ('object','target','origin','mirror_object','auxiliary_target'):
    linked(o,getattr(m,prop,None),'modifier')
   if m.type=='NODES':
    tree(o,m.node_group)
    for sock in m.node_group.interface.items_tree if m.node_group else []:
     if getattr(sock,'socket_type',None)!='NodeSocketObject' or getattr(sock,'in_out',None)!='INPUT':continue
     linked(o,getattr(sock,'default_value',None),'group interface')
     try:linked(o,m[sock.identifier],'modifier socket')
     except (KeyError,TypeError):pass
 linked(rigof(sc),sc.camera,'camera')
 try:v8.inspect_links(sc);legacy=True
 except Exception as exc:legacy=repr(exc)
 return dict(static_tables=sorted(static),drivers=driver_count,invalid_drivers=sorted(broken),counts={a:len(q)for a,q in sorted(members.items())},external_object_links=sorted(bad),geometry_object_targets=sorted(links),legacy_roll_and_seam_validation=legacy)
def layout(sc):
 out={}
 for k,o in ids(sc).items():
  m=o.data
  lengths=vec(m.polygons,'loop_total').ravel()
  assert np.isfinite(vec(m.vertices,'co',3,'f')).all()
  assert all(np.isfinite(vec(u.data,'uv',2,'f')).all()for u in m.uv_layers)
  assert not m.shape_keys or all(len(t.data)==len(m.vertices) and np.isfinite(vec(t.data,'co',3,'f')).all() for t in m.shape_keys.key_blocks)
  out[k]=dict(v=len(m.vertices),e=len(m.edges),faces=len(m.polygons),q=int((lengths==4).sum()),tri=len(m.loop_triangles),uv=[t.name for t in m.uv_layers],mats=[ma.name if ma else '' for ma in m.materials],keys=len(m.shape_keys.key_blocks) if m.shape_keys else 0)
 return out
def main():
 sc=source()['Q1'];activate(sc,0)
 orig=auditmesh(sc);base=bones(sc);tex=packed();old=anchors()
 ref={tuple(k.split('_')):np.asarray(v,dtype=int).T for k,v in json.loads((D.parent/'V52.13/Mapping/seams13.json').read_bytes())['seams'].items()};count=sum(len(v[0])for v in ref.values());assert count==282
 print('Source OK',flush=True)
 rr.load(target);pool={sc['trial']:sc for sc in B.scenes}
 assert set(pool)==set(keys)
 cert=dict(target=target.name,sha256=rr.sha(target),source_sha256=rr.sha(Q),source='V53.1 / Q1 H2',frames=frames,seam_count=count,scenes={},default=C.scene['trial'],packed=packed()==tex,packed_count=len(tex),libraries=len(B.libraries))
 users={};mo={};layouts={};hist={};checks={}
 for n in keys:
  sc=pool[n];activate(sc,0)
  assert bones(sc)==base
  mo[n]=auditmesh(sc);info=layout(sc);layouts[n]=info
  total={k:sum(y[k]for y in info.values()) for k in ('v','e','faces','q','tri')}
  report=cert['scenes'][n]=dict(parts=info,total=total,armature=len(base),joints_identical=True,inspection=inspect(sc,users,old),seam=seamcheck(sc,ref),diff=compare(orig,mo[n]))
  print(n,total,report['seam']['worst_mm'],report['inspection']['invalid_drivers'][:2],report['inspection']['external_object_links'][:2],flush=True)
  hist[n]=[];indices=[]
  for f in range(172):
   activate(sc,f)
   hist[n].append(digest(bonemat(sc)))
   p=posed(sc,seamnames)
   indices.append(float(max(np.linalg.norm(p[i][x]-p[j][y],axis=1).max()*1000 for (i,j),(x,y) in ref.items())))
  report['gap_mm']=indices
  if n=='R0':assert not any(report['diff'].values())
  if n!='R0':
   assert hist[n]==hist['R0'],[j for j in range(172)if hist['R0'][j]!=hist[n][j]]
   assert all(k not in report['diff']['topo'] for k in ['Metal','Seat','Pin','0010','0422','0423','0538','0539'])
   report['material_slot_changes']=[k for k in info if layouts[n][k]['mats']!=layouts['R0'][k]['mats']]
   m=ids(sc)['0972'].data
   attr=m.attributes.get('v5212_source0972')
   if attr:report['base_body_index_count']=len(attr.data)
 cert.update(skeleton_frames_equal=True,shared=sorted(set(k for (k,x),names in users.items() if len(names)>1)),materials=materials(pool['R1']))
 print('Verified',cert['packed'],cert['packed_count'],cert['shared'],'max gaps',[max(t['gap_mm']) for t in cert['scenes'].values()],flush=True)
 rr.dump(D/'Audit/check532.json' if target==P else target.with_suffix('.verify.json'),cert)
main()
