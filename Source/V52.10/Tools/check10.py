"""Read-only V52.10 scene audit against V52.9 E2. Run in background with -- Temp/trial2.blend, or no path for final."""
from pathlib import Path
import sys,hashlib,json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core10 import *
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
 src=source();activate(src,0)
 orig=auditmesh(src);skeleton=bones(src);tex=packed();old=anchors();oldm=materials(src);src_links=inspect(src,{},old)
 names=list(orig);ref=pairs(posed(src,seamnames))
 count=sum(len(v[0])for v in ref.values());assert count==282,count
 print('source',len(names),len(skeleton),len(tex),count,flush=True)
 cert=dict(target=target.name,sha256=rr.sha(target),source_sha256=rr.sha(Q),source='V52.9 E2',frames=frames,
  seam_reference={'method':'All original E2 F0 evaluated vertex pairs closer than 0.01 mm between four panels and the two separate joining strips. All frame distances measured in world space.','pairs':count,'groups':{i+'_'+j:len(v[0])for (i,j),v in ref.items()},'hash':digest([v.tolist()for pair in ref.values()for v in pair])},
  source_mesh_sha=digest(orig),source_skeleton_sha=digest(skeleton),source_images_sha=digest(tex),scenes={})
 history=[]
 for f in range(110):
  activate(src,f);history.append((posed(src,names),bonemat(src)))
 print('source evaluated',flush=True)
 rr.load(target)
 assert len(B.scenes)==4
 cert['default_scene']=C.scene['trial'];cert['libraries']=[b.name for b in B.libraries]
 images=packed();cert['images']=images;cert['images_match_source']=tex==images
 cert['missing_source_images']=sorted(set(tex)-set(images))
 current=anchors();cert['V44_shared_static_tables']=current
 valid={n for n,x in current.items()if x.get('static') and x==old.get(n)}
 cert['V44_matches_source']=len(valid)==len(old)==len(current)
 cert['material_nodes_before']=oldm
 cert['material_nodes_after']=materials(C.scene)
 cert['source_links']=src_links
 ss={s['trial']:s for s in B.scenes};users={};ok=True
 assert set(ss)=={'A0','A1','A2','A3'}
 for key in sorted(ss):
  sc=ss[key];activate(sc,0)
  links=inspect(sc,users,valid);cur=auditmesh(sc);sk=bones(sc)
  links['same_geometry_links_as_source']=links['geometry_object_targets']==src_links['geometry_object_targets'] and links['static_tables']==src_links['static_tables']
  assert set(cur)==set(orig)
  if key=='A0':base=cur
  dif=compare(orig if key=='A0' else base,cur)
  assert len(sk)==len(skeleton)
  diffsk=[n for n in skeleton if sk[n][3:]!=skeleton[n][3:]]
  changed=[n for n in skeleton if sk[n][:3]!=skeleton[n][:3]]
  seam=seamcheck(sc,ref)
  item=dict(mesh_comparison_to='V52.9 E2'if key=='A0'else'A0',meshes=len(cur),mesh_sha=digest(cur),changed_mesh_fields=dif,bones=len(sk),bone_sha=digest(sk),bone_order_match=list(sk)==list(skeleton),bone_links_or_flags_changed=changed,bone_rest_changed=diffsk,seams=seam,links=links)
  cert['scenes'][key]=item
  print(key,'changed',[(n,len(x))for n,x in dif.items()],'bones',len(diffsk),len(changed),'seams',seam['worst_mm'],'external',links['external_object_links'][:2],flush=True)
  ok=ok and links['legacy_roll_and_seam_validation'] is True and links['same_geometry_links_as_source'] and not links['invalid_drivers']
  ok=ok and not(any(dif[n]for n in ('topo','uv','weights')) or changed or links['external_object_links']) and item['bone_order_match'] and seam['worst_mm']<=.01
  if key=='A0':
   a0={};mx=0.;bm=0.;nm=0;exact=0
   for f,(v,mat) in enumerate(history):
    activate(sc,f);cur=posed(sc,names);m=bonemat(sc)
    same=np.array_equal(mat,m);dm=float(np.abs(mat-m).max());bm=max(bm,dm)
    mmd={}
    for n in names:
     if np.array_equal(v[n],cur[n]):continue
     assert v[n].shape==cur[n].shape,(f,n)
     dist=float(np.linalg.norm(v[n]-cur[n],axis=1).max())*1000.
     mmd[n]=dist;mx=max(mx,dist)
    nm+=len(mmd)
    if same and not mmd:exact+=1
    else:a0[f]=dict(matrix_max_abs=dm,changed=len(mmd),largest_mm=sorted(mmd.items(),key=lambda x:-x[1])[:8])
   cert['original_motion']=dict(source_frame_range=[0,109],evaluated_mesh_frames=len(history)*len(names),evaluated_mesh_frames_not_bit_equal=nm,exact_frames=exact,max_vertex_delta_mm=mx,max_pose_bone_matrix_abs=bm,differences=a0)
   print('A0',exact,'of 110 frames exact, vertex max mm',mx,'bone matrix max',bm,flush=True)
   ok=ok and not any(dif.values()) and not diffsk and mx<.001 and bm<1e-6
   history.clear()
 cert['shared_datablocks']={category:sum(1 for (cat,ptr),keys in users.items()if cat==category and len(keys)>1)for category in sorted({c for c,u in users})}
 cert['scope']='Geometry object targets, modifier/object parents, constraints, drivers, actions and mesh/armature/shape key ownership. Materials, lights and world may be shared. UV correspondence covers all existing layers, including absent UVs. Polygon topology and tessellation reported separately. F0–109 sampled at whole frames in viewport dependency graph.'
 cert['ok']=bool(ok and cert['V44_matches_source'] and not cert['material_nodes_after']['unresolved_drivers'] and len(images)==6 and all(images.values()) and not cert['libraries'] and cert['images_match_source'] and not any(cert['shared_datablocks'].values()))
 rr.dump(D/'Audit/check10.json',cert)
 print('shared',cert['shared_datablocks'],'packed match',cert['images_match_source'],'OK',cert['ok'],flush=True)
if __name__=='__main__':main()
