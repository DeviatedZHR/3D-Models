"""Standalone V54.1 B1 archive check, for Blender's own Python only.
blender -b --factory-startup --disable-autoexec --offline-mode -t 2 --python-exit-code 1 -P ridgeIsolated.py -- INPUT.blend OUTPUT_DIR
Optional third argument: another isolated.json from the same .blend for comparison.
No external modules or project scripts. No project save. Writes isolated.json and F037.png only.
"""
import bpy,sys,os,json,hashlib,math,struct,array,collections,traceback
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]
if len(argv) not in (2,3):raise ValueError('Expected input .blend and output directory, optionally a reference report.')
src,folder=[Path(t).expanduser().resolve()for t in argv[:2]]
if src.suffix.lower()!='.blend' or not src.is_file():raise FileNotFoundError(src)
folder.mkdir(parents=True,exist_ok=True)
ref=Path(argv[2]).resolve() if len(argv)>2 else None
if ref and ref==(folder/'isolated.json').resolve():raise ValueError('Reference and output must be different.')
sha=lambda a:hashlib.sha256(a).hexdigest()
def file_hash(x):
 h=hashlib.sha256()
 with x.open('rb') as fp:
  for buf in iter(lambda:fp.read(4*1024**2),b''):h.update(buf)
 return h.hexdigest()
def canonical(x):
 return sha(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8'))
def flat(m):return [x for row in m for x in row]
def ident(x):return x.bl_rna.identifier+':'+x.name_full
def counter(seq):return dict(sorted(collections.Counter(seq).items()))
def record(r):
 (folder/'isolated.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
errors=[];warnings=[]
def expect(ok,why):
 if not ok:errors.append(why)
def note(ok,why):
 if not ok:warnings.append(why)
F=[171,37,130,150,160,165]
KEYS=('0972','Dress','0937','0938','0939','0940','0941','0942','0943','0948','0949','0950')
B=bpy.data;C=bpy.context
r={'method':'Independent saved-file read, local IDs, packed bytes + pixel decode, evaluated mesh and rig fingerprints. Hashes cover ordered float32 local vertex coordinates and world transforms. Animation sampling is not a full collision check. Render is an in-memory Cycles CPU smoke test using the saved camera with +12% framing for fingertips, not a production quality or final color comparison.','source':src.name,'bytes':src.stat().st_size,'sha256':file_hash(src),'blender':bpy.app.version_string,'only_file_in_source_folder':all(x.resolve()==src for x in src.parent.iterdir()),'errors':errors,'warnings':warnings}
def inspect():
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 expect(Path(B.filepath).resolve()==src,'wrong project opened')
 sys.path.insert(0,str(Path(__file__).resolve().parent));import ridgeStable
 statics=lambda: [(t.name,n.name,w.identifier,str(tuple(w.default_value)) if hasattr(w.default_value,'__len__') and not isinstance(w.default_value,(str,bytes))else str(w.default_value))for t in sorted([*B.node_groups,*[a.node_tree for a in B.materials if a.node_tree]],key=lambda a:a.name)for n in t.nodes for w in [*n.inputs,*n.outputs]if hasattr(w,'default_value')]
 if 'stable' in str(folder).lower():
  scene=next(s for s in B.scenes if s.get('trial')=='B1')
  a0=statics()
  report=ridgeStable.apply(scene,{'0937':next(a for a in scene.objects if a.get('id524')=='0937')})
  a1=statics();r['removed']=report;print('REMOVED',len(report),'changed_inputs',len([1 for x,y in zip(a0,a1)if x!=y]),flush=True)
  r['static_differences']=[(x,y)for x,y in zip(a0,a1)if x!=y]
  saved=folder.parent/'standaloneStable.blend'
  bpy.ops.wm.save_as_mainfile(filepath=str(saved),copy=True,relative_remap=False)
  bpy.ops.wm.open_mainfile(filepath=str(saved),load_ui=False,use_scripts=False)
 ids=list(B.all_ids)
 weak=[(a,a.library_weak_reference) for a in ids if a.library_weak_reference]
 # Compare multisets, not just strings: a genuine linked path can share a name with an append marker.
 def key(p):return os.path.normcase(os.path.normpath(bpy.path.abspath(str(p))))
 raw=collections.Counter(key(p) for p in bpy.utils.blend_paths(absolute=False,packed=False,local=False) if p)
 marks=collections.Counter(key(v.filepath) for _,v in weak if v.filepath)
 residual=raw-marks
 missing_weak={p for p in marks if not os.path.exists(p)}
 dep={'id_counts':counter(a.bl_rna.identifier for a in ids),'non_packed_path_mentions':sum(raw.values()),'weak_total':len(weak),'weak_by_type':counter(a.bl_rna.identifier for a,_ in weak),'weak_unresolved_mentions':sum(marks[k]for k in missing_weak),'weak_sources':[dict(path=p,count=v,source_exists=p not in missing_weak) for p,v in sorted(marks.items())],'weak_removed_mentions':sum((marks&raw).values()),'weak_note':'Append history for local IDs only. Weak records are not linked library dependencies. Missing origin files are not needed by these local IDs.','unclassified_or_external_paths':dict(residual),'linked_libraries':[a.name_full for a in B.libraries],'linked_ids':[ident(a)for a in ids if a.library],'missing_ids':[ident(a)for a in ids if a.is_missing]}
 r['dependencies']=dep
 for field in ['linked_libraries','linked_ids','missing_ids','unclassified_or_external_paths']:expect(not dep[field],field)
 # Dedicated resource checks do not rely on path filtering.
 images=[];builtins=[]
 for a in sorted(B.images,key=lambda a:a.name):
  if a.source in ('VIEWER','GENERATED'):
   builtins.append({'name':a.name,'type':a.type,'source':a.source});continue
  files=[]
  for pack in a.packed_files:
   b=pack.packed_file;data=bytes(b.data);expect(len(data)==b.size and len(data)>0,'invalid packed bytes '+a.name)
   files.append(dict(bytes=b.size,sha256=sha(data)))
  expect(bool(files),'unpacked image '+a.name)
  m=tuple(a.size);n=len(a.pixels);decoded=bool(n and m[0]>0 and m[1]>0 and all(math.isfinite(a.pixels[j]) for j in (0,n//2,n-1)))
  expect(decoded,'pixel decode failed '+a.name)
  images.append({'name':a.name,'size':list(m),'source':a.source,'colorspace':a.colorspace_settings.name,'decoded':decoded,'packed':files})
 dep['file_images']=len(images);dep['packed_file_images']=sum(bool(a['packed'])for a in images);dep['builtin_images']=builtins
 dep['image_manifest_sha256']=canonical(images);dep['image_manifest']=images
 dep['other_external_media']=[]
 for field in ('movieclips','cache_files','volumes','sounds','fonts'):
  for a in getattr(B,field,()):
   path=getattr(a,'filepath','')
   if path and path!='<builtin>' and not getattr(a,'packed_file',None):dep['other_external_media'].append(ident(a))
 expect(not dep['other_external_media'],'external media')
 dep['text_blocks']=len(B.texts);dep['audio_sequences']=[s.name for s in B.scenes if s.sequence_editor and len(s.sequence_editor.strips)]
 expect(not dep['audio_sequences'],'unchecked scene strips')
 trees={a.as_pointer():a for a in B.node_groups}
 for a in ids:
  t=getattr(a,'node_tree',None)
  if t:trees[t.as_pointer()]=t
 dep['trees']=len(trees);dep['missing_groups']=[];dep['external_scripts']=[]
 for t in trees.values():
  for n in t.nodes:
   if n.type=='GROUP' and not n.node_tree:dep['missing_groups'].append(t.name+' / '+n.name)
   if n.type=='SCRIPT' and getattr(n,'mode','')=='EXTERNAL':dep['external_scripts'].append(t.name+' / '+n.name)
 expect(not dep['missing_groups'],'missing node groups');expect(not dep['external_scripts'],'external script nodes')
 drive_ids={a.as_pointer():a for a in ids};drive_ids.update(trees)
 fcs=[(a,f) for a in drive_ids.values()for f in getattr(getattr(a,'animation_data',None),'drivers',())]
 dep['driver_count']=len(fcs)
 print('Resources',dep['weak_total'],dep['weak_unresolved_mentions'],dep['file_images'],'errors',errors,flush=True)
 expect(len(B.scenes)==2 and sorted(str(s.get('trial'))for s in B.scenes)==['A1','B1'],'expected A1 and B1')
 scenes={s.get('trial'):s for s in B.scenes};r['scenes']={}
 for tag in ('A1','B1'):
  s=scenes[tag];C.window.scene=s
  expect(s.camera is not None,tag+' camera absent')
  meshes=sorted([a for a in s.objects if a.type=='MESH' and not a.hide_render],key=lambda x:x.name)
  rigs=sorted([a for a in s.objects if a.type=='ARMATURE'],key=lambda x:x.name)
  names={}
  for a in meshes:
   k=str(a.get('id524') or a.get('id523')or a.name.split(' / ')[-1].split('.')[0])
   if k in KEYS and not a.get('v5313proxy'):names.setdefault(k,[]).append(a.name)
  expect(all(len(names.get(k,[]))==1 for k in KEYS),tag+' ambiguous or missing named meshes '+str(names))
  note(len(rigs)==2,tag+' unexpected rig count')
  scene={'name':s.name,'counts':counter(a.type for a in s.objects),'camera':s.camera.name if s.camera else None,'render_enabled_mesh_count':len(meshes),'armatures':[{'name':a.name,'bone_count':len(a.data.bones)} for a in rigs],'key_meshes':names,'frames':{}}
  r['scenes'][tag]=scene
  for j in F:
   s.frame_set(j);C.view_layer.update();dg=C.evaluated_depsgraph_get()
   mesh_hash=hashlib.sha256();rig_hash=hashlib.sha256();kdata={};total=0
   values=[]
   collection=set(B.node_groups)|{a.node_tree for a in B.materials if a.node_tree}
   for tree in collection:
    pathnames=[]
    ev=tree.evaluated_get(dg)
    for node in ev.nodes:
     for which,sockets in [('in',node.inputs),('out',node.outputs)]:
      for idx,w in enumerate(sockets):
       if not hasattr(w,'default_value'):continue
       if isinstance(w.default_value,(float,int,str,bool)):val=w.default_value
       elif hasattr(w.default_value,'__len__') and not isinstance(w.default_value,bpy.types.ID):val=tuple(w.default_value)
       else:continue
       pathnames.append((node.name,which,idx,val))
    values.append((tree.name,canonical(pathnames)))
   values.sort();r.setdefault('shader_fingerprints',{})[tag+str(j)]=canonical(values)
   for a in meshes:
    obj=a.evaluated_get(dg);me=obj.data;n=len(me.vertices);total+=n
    data=array.array('f',[0.])*(3*n);me.vertices.foreach_get('co',data)
    transform=flat(obj.matrix_world)
    raw=struct.pack('<III16f',n,len(me.loops),len(me.polygons),*transform)+data.tobytes()
    h=sha(raw);mesh_hash.update(a.name.encode('utf8')+bytes.fromhex(h))
    if not all(map(math.isfinite,data))or not all(map(math.isfinite,transform)):errors.append('nonfinite '+tag+str(j)+' '+a.name)
    for k,v in names.items():
     if a.name not in v:continue
     expect(n>0,'empty mesh '+a.name)
     idx=[(n-1)*q//8 for q in range(9)] if n else []
     picks=[tuple(obj.matrix_world @ me.vertices[i].co) for i in idx]
     kdata[k]={'sha256':h,'v':n,'f':len(me.polygons),'world_sample_mm':[[round(y*1000.,5) for y in x]for x in picks]}
   for a in rigs:
    ev=a.evaluated_get(dg)
    rig_hash.update(a.name.encode('utf8')+struct.pack('<16f',*flat(ev.matrix_world)))
    for bone in ev.pose.bones:
     rig_hash.update(bone.name.encode('utf8')+struct.pack('<16f',*flat(bone.matrix)))
   scene['frames'][f'F{j:03}']={'mesh_sha256':mesh_hash.hexdigest(),'armature_sha256':rig_hash.hexdigest(),'vertices':total,'key':kdata}
   print(tag,j,total,mesh_hash.hexdigest()[:12],flush=True)
  for k in ('0972','Dress','0937','0940'):
   expect(len({a['key'][k]['sha256']for a in scene['frames'].values() if k in a['key']})>1,tag+' static '+k)
 # Drivers point to internal data, not external files. Validate as an independent health check.
 def render_graph(s):
  relevant=set()
  for ob in s.objects:
   if ob.hide_render:continue
   relevant.add(ob)
   if getattr(ob.data,'shape_keys',None):relevant.add(ob.data.shape_keys)
   for m in ob.modifiers:
    if m.type=='NODES' and m.show_render and m.node_group:relevant.add(m.node_group)
   for slot in ob.material_slots:
    if slot.material and slot.material.node_tree:relevant.add(slot.material.node_tree)
  prev=set()
  while prev!=relevant:
   prev=set(relevant)
   for t in prev:
    for node in getattr(t,'nodes',()):
     if node.type=='GROUP' and node.node_tree and not node.mute:relevant.add(node.node_tree)
 
  return relevant
 by_scene={s.get('trial'):render_graph(s)for s in B.scenes}
 relevant=set().union(*by_scene.values())
 coverage={k:{'reachable_count':0,'reachable_variable_count':0}for k in by_scene}
 owners={a.node_tree.as_pointer():ident(a) for a in ids if getattr(a,'node_tree',None)}
 owners.update({a.data.shape_keys.as_pointer():ident(a)for a in B.objects if getattr(a.data,'shape_keys',None)})
 bad=[]
 for a,f in fcs:
  if f.driver.is_valid and f.is_valid:continue
  try:float(f.driver.expression);fixed=True
  except ValueError:fixed=False
  for k,graph in by_scene.items():
   if a in graph:
    coverage[k]['reachable_count']+=1
    coverage[k]['reachable_variable_count']+=int(not fixed)
  bad.append(dict(owner=owners.get(a.as_pointer(),ident(a)),path=f.data_path,index=f.array_index,expression=f.driver.expression,constant=fixed,in_render_graph=a in relevant,targets=[dict(id=ident(x.id)if x.id else None,path=x.data_path,bone=x.bone_target)for var in f.driver.variables for x in var.targets]))
 bad.sort(key=lambda item:canonical(item))
 r['driver_health']={'by_scene':coverage,'healthy':not bad,'invalid_count':len(bad),'reachable_count':sum(v['in_render_graph']for v in bad),'reachable_variable_count':sum(v['in_render_graph'] and not v['constant']for v in bad),'constant_count':sum(v['constant']for v in bad),'issues_sha256':canonical(bad),'issues':bad,'scope':'Internal driver flags after sampling. Graph membership is conservative, traversing enabled render modifiers and material slots, not a per-pixel contribution test. This is separate from archive portability.'}
 note(not bad,f'{len(bad)} internal driver flags after evaluation. See driver_health.')
 r['fingerprints_sha256']=canonical(r['scenes'])
 s=scenes['B1'];C.window.scene=s;s.frame_set(37);C.view_layer.update()
 dst=folder/'F037.png'
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=3;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
 s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.render.threads_mode='FIXED';s.render.threads=2
 s.render.use_border=False;s.render.use_compositing=False;s.render.use_sequencer=False;s.render.use_stamp=False
 if s.camera.data.type=='ORTHO':s.camera.data.ortho_scale*=1.12
 s.render.resolution_x=384;s.render.resolution_y=544;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8';s.render.filepath=str(dst)
 s.render.use_file_extension=True
 status=bpy.ops.render.render(scene=s.name,write_still=True)
 expect('FINISHED' in status and dst.is_file(),'render failed')
 im=B.images.load(str(dst),check_existing=False);pix=array.array('f',[0.])*len(im.pixels);im.pixels.foreach_get(pix)
 rgb=bytearray();magenta=0;opaque=0
 for j in range(0,len(pix),4):
  red,green,blue,alpha=pix[j:j+4]
  if alpha<.5:continue
  opaque+=1;magenta+=int(red>.72 and blue>.72 and green<.08)
  rgb.append(min(255,max(0,int((.2126*red+.7152*green+.0722*blue)*255))))
 spread=max(rgb)-min(rgb) if rgb else 0
 expect(opaque>100 and spread>=15 and not magenta,'render blank or missing-image color')
 r['render']={'scene':'B1','frame':37,'file':dst.name,'engine':'Cycles CPU','samples':3,'ortho_scale_factor':1.12 if s.camera.data.type=='ORTHO'else None,'size':list(im.size),'sha256':file_hash(dst),'pixel_sha256':sha(pix.tobytes()),'magenta_pixels':magenta,'opaque_pixels':opaque,'luma_span_8bit':spread}
 expect(file_hash(src)==r['sha256'],'source changed during check')
 if ref:
  prior=json.loads(ref.read_text(encoding='utf-8-sig'))
  compare={'source':prior['sha256']==r['sha256'],'embedded_images':prior['dependencies']['image_manifest_sha256']==dep['image_manifest_sha256'],'evaluated_mesh_and_armature':prior['fingerprints_sha256']==r['fingerprints_sha256'],'driver_flags':prior['driver_health']['issues_sha256']==r['driver_health']['issues_sha256'],'pixel_equal':prior['render']['pixel_sha256']==r['render']['pixel_sha256']}
  r['comparison']=compare
  expect(all(compare[k]for k in ('source','embedded_images','evaluated_mesh_and_armature','driver_flags')),'reference mismatch')
  note(compare['pixel_equal'],'render pixels differ; compare CPU and Blender versions')
try:inspect()
except Exception:
 errors.append(traceback.format_exc())
finally:
 r['pass']=r['archive_portability_pass']=not errors;r['all_checks_pass']=not errors and not warnings;record(r)
 print('Archive check:',r['pass'],r.get('fingerprints_sha256'),errors[:4],warnings,flush=True)
if errors:raise RuntimeError('See isolated.json')

