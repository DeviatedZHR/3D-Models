"""Read-only V52.11 verification against V52.10. Run in background with -- Temp/trial2.blend, or no path for final."""
from pathlib import Path
import sys,hashlib,json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core11 import *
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
def main():
 src=source();orig={};history={};base={}
 for n in ['A0','A3']:
  sc=src[n];activate(sc,0)
  orig[n]=auditmesh(sc);base[n]=bones(sc);history[n]=[]
  if n=='A0':
   tex=packed();old=anchors();ref=pairs(posed(sc,seamnames));baseline=inspect(sc,{},old)
  for f in range(171):
   activate(sc,f);v=posed(sc,sorted(orig[n]));history[n].append((digest(*v.values()),digest(bonemat(sc))))
  print('original',n,flush=True)
 count=sum(len(v[0])for v in ref.values());assert count==282,count
 rr.dump(D/'Audit/seams11.json',{i+'_'+j:np.column_stack(ab).tolist() for (i,j),ab in ref.items()})
 cert=dict(target=target.name,sha256=rr.sha(target),source_sha256=rr.sha(Q),source='V52.10',frames=frames,seam_count=count,scenes={})
 rr.load(target);ss={sc['trial']:sc for sc in B.scenes}
 assert set(ss)==set(keys)
 cert['default_scene']=C.scene['trial'];cert['libraries']=[b.name for b in B.libraries]
 cert['images']=packed();cert['images_match_source']=tex==cert['images']
 valid={n for n,x in anchors().items() if x.get('static') and x==old.get(n)}
 cert['V44_matches_source']=len(valid)==len(old)==len(anchors());cert['material_check']=materials(C.scene)
 users={};ok=True
 for n in keys:
  sc=ss[n];activate(sc,0);cur=auditmesh(sc);bone=bones(sc);standard=n if n in orig else 'A3'
  assert set(cur)==set(orig[standard])
  dif=compare(orig[standard],cur);links=inspect(sc,users,valid)
  parent=[b for b in base[standard] if base[standard][b][:3]!=bone[b][:3]]
  rest=[b for b in base[standard] if base[standard][b][3:]!=bone[b][3:]]
  mism=[];samples={};worst=0;invalid=0
  for f in range(171):
   activate(sc,f);p=posed(sc,sorted(orig[standard]) if n in orig else seamnames)
   if n in orig and history[n][f]!=(digest(*p.values()),digest(bonemat(sc))):mism.append(f)
   mx=max(float(np.linalg.norm(p[i][a]-p[j][b],axis=1).max())*1000. for (i,j),(a,b) in ref.items())
   worst=max(worst,mx);invalid+=int(mx>.01)
   if f in frames:samples[f]=mx
  item=cert['scenes'][n]=dict(base=standard,meshes=len(cur),mesh_sha=digest(cur),bone_sha=digest(bone),bones=len(bone),changed=dif,bone_parent_flags=parent,bone_rest=rest,seam_worst_mm=worst,seam_bad_frames=invalid,seam_samples=samples,links=links,control_nonidentical_frames=mism if n in orig else None)
  passed=not (dif["topo"] or dif['uv'] or parent or links['invalid_drivers'] or links['external_object_links'] or invalid or mism)
  if n in orig:passed=passed and not(any(dif.values()) or rest)
  if n!='B3':passed=passed and not dif['weights']
  ok=ok and passed and links['legacy_roll_and_seam_validation'] is True
  print(n,passed,'mesh',[(k,len(v)) for k,v in dif.items()],'links',links['external_object_links'][:3],'driver',links['invalid_drivers'][:2],links['legacy_roll_and_seam_validation'],'seam',worst,'mismatch',len(mism),flush=True)
 cert['shared_datablocks']={category:sum(1 for (cat,ptr),uk in users.items()if cat==category and len(uk)>1)for category in sorted({c for c,u in users})}
 cert['scope']='Controls compared to V52.10 evaluated mesh vertex matrices and pose matrices frames 0–170 inclusive. Seam pairs selected at A0 F0 using 0.01 mm criterion across 4 panels and 2 joining strips. Triangle tessellations are separately checked.'
 cert['ok']=bool(ok and cert['V44_matches_source'] and not cert['material_check']['unresolved_drivers'] and len(tex)==6 and all(tex.values()) and not cert['libraries'] and cert['images_match_source'] and not any(cert['shared_datablocks'].values()))
 rr.dump(D/'Audit/check11.json',cert)
 print('shared',cert['shared_datablocks'],'OK',cert['ok'],flush=True)
if __name__=='__main__':main()
