"""Blender offline audit. Reuses V53.14 thresholds. Read only in both Blend files."""
import bpy,numpy as np,json,csv,hashlib,re,sys
from pathlib import Path
from collections import Counter
F=Path(__file__).resolve().parent;P=F.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def sig(d):return sha(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8'))
def plain(x):
 if isinstance(x,(bool,str,int)):return x
 if isinstance(x,float):return round(x,7)
 if hasattr(x,'name'):return re.sub(r'\.\d{3}$','',x.name)
 if hasattr(x,'__len__'):
  try:return [plain(a)for a in x]
  except:pass
 return None
def materials(mat,seen,imgcache):
 def nodes(tree):
  if tree==None:return None
  key=tree.as_pointer()
  if key in seen:return seen[key]
  out=[]
  for node in tree.nodes:
   info={k:plain(getattr(node,k))for k in ('type','mute','is_active_output','operation','blend_type','interpolation_type','uv_map','layer_name','data_type','attribute_name','attribute_type','interpolation','extension','clamp','use_clamp','vector_type','space','distribution','projection','projection_blend','rotation_type','convert_from','convert_to','invert','samples')if hasattr(node,k)}
   info['inputs']=[plain(getattr(a,'default_value',None))for a in node.inputs]
   info['outputs']=[plain(getattr(a,'default_value',None))for a in node.outputs] if node.type in ('RGB','VALUE') else []
   if node.type=='GROUP':info['group']=nodes(node.node_tree)
   if node.type=='VALTORGB':
    r=node.color_ramp;info['ramp']=[r.interpolation,r.color_mode,r.hue_interpolation,[(plain(k.position),plain(k.color))for k in r.elements]]
   if node.type=='TEX_IMAGE' and node.image is not None:
    im=node.image
    if im.name not in imgcache:imgcache[im.name]=dict(content=sha(im.packed_file.data) if im.packed_file else None,colorspace=im.colorspace_settings.name,alpha=im.alpha_mode,dimensions=list(im.size))
    info['image']=imgcache[im.name]
   out.append([node.name,info])
  links=sorted((k.from_node.name,k.from_socket.identifier,k.to_node.name,k.to_socket.identifier,k.is_muted)for k in tree.links)
  info=dict(nodes=sorted(out),links=links)
  seen[key]=sig(info);return seen[key]
 return {'tree':nodes(mat.node_tree),'display':plain(mat.diffuse_color),'backface_culling':mat.use_backface_culling,'render_method':mat.surface_render_method}
def uvals(t,a,mask):
 p=t[mask].astype('d');b=a[mask]
 i=p[:,1]-p[:,0];j=p[:,2]-p[:,0];cross=i[:,0]*j[:,1]-i[:,1]*j[:,0]
 bad=np.abs(cross)<1.e-11;outside=((p>1+1.e-6)|(p< -1.e-6)).any((1,2));neg=cross< -1.e-11
 assert np.isfinite(p).all() and np.isfinite(b).all()
 z={'triangles':len(p),'min':p.min((0,1)).round(7).tolist(),'max':p.max((0,1)).round(7).tolist(),'signature':sha(p.astype('f').tobytes())}
 for key,m in [('degenerate',bad),('outside_01',outside),('negative_uv',neg)]:
  z[key]=int(m.sum());z[key+'_area_share']=round(float(b[m].sum()/max(1e-9,b.sum())),8)
 return z
def audit_scene(sc):
 bpy.context.window.scene=sc;sc.frame_set(171);dg=bpy.context.evaluated_depsgraph_get()
 out={};imgs={};mats={};seen={}
 for o in sc.objects:
  if o.type!='MESH' or o.hide_render:continue
  ev=o.evaluated_get(dg);me=ev.data;me.calc_loop_triangles()
  if not me.loop_triangles:continue
  key='Waist' if o.get('waist13') else o.get('id524',o.get('id523','')) or re.sub(r'\.\d{3}$','',o.name)
  assert key not in out,key
  loop=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',loop.ravel())
  vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);orig=vi[loop]
  vv=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',vv.ravel())
  M=np.asarray(ev.matrix_world,dtype='d');p=(vv@M[:3,:3].T+M[:3,3])[orig]*1000
  area=.5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
  mid=np.empty(len(loop),'i');me.loop_triangles.foreach_get('material_index',mid)
  slots=[]
  for s in ev.material_slots:
   mat=s.material
   if mat:
    if mat.name not in mats:mats[mat.name]=materials(mat,seen,imgs)
    slots.append(sig(mats[mat.name]))
   else:slots.append('-')
  uv={};panel={};uv_hash={}
  polyidx=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',polyidx)
  for layer in me.uv_layers:
   a=np.empty((len(me.loops),2),'f');layer.data.foreach_get('uv',a.ravel())
   uv_hash[layer.name]=sha(a.tobytes())
   uv[layer.name]=uvals(a[loop],area,np.ones(len(area),bool))
   if key=='0940'and layer.name=='PMX_UV':
    pi=np.array([t.polygon_index for t in me.loop_triangles]);mark={}
    for j in np.unique(pi):
     k=np.flatnonzero(pi==j);v=a[loop[k]].astype('d');e,g=v[:,1]-v[:,0],v[:,2]-v[:,0];uvarea=np.abs(e[:,0]*g[:,1]-e[:,1]*g[:,0])*.5
     if len(k)>1 or uvarea.min()<5.e-12:
      mark[str(j)]={'tris':orig[k].tolist(),'loop':loop[k].tolist(),'uv_area':uvarea.tolist(),'mm2':np.round((np.linalg.norm(np.cross((p[k,1]-p[k,0]),(p[k,2]-p[k,0])),axis=1)*.5),6).tolist()}
    (P/'Temp'/('uv_quads_'+sc['trial']+'.json')).write_text(json.dumps(mark),'utf8')
   if key=='Dress':
    n=int(o['skin14']);panel[layer.name]={k:uvals(a[loop],area,m)for k,m in [('upper',orig.max(1)<n),('join',(orig.max(1)>=n)&(orig.min(1)<n)),('lower',orig.min(1)>=n)]}
  selected=next((l.name for l in me.uv_layers if l.active_render),me.uv_layers.active.name if len(me.uv_layers)else None)
  out[key]=dict(name=o.name,vertices=len(me.vertices),triangles=len(loop),area_cm2=round(float(area.sum())/100,4),topology=sha(orig.tobytes()),polygon_hash=sha(vi.tobytes()+polyidx.tobytes()),polygon_count=len(polyidx),per_corner_hash=uv_hash,uv=uv,dress=panel,first=selected,material_signatures=slots,slot_names=[s.material.name if s.material else '-'for s in ev.material_slots],assignment=sha(mid.tobytes()))
 return dict(objects=out,mats=mats,images=imgs)
def read(ver,tags):
 p=next((P.parent/ver/'Blender').glob('*.blend'));h=sha(p.read_bytes())
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False);ret=[]
 for name in tags:
  sc=next(a for a in bpy.data.scenes if a.get('trial')==name)
  z=audit_scene(sc);z.update(file=p.name,sha256=h,trial=name,frame=171,blender=bpy.app.version_string);ret.append(z)
  print(name,h,len(z['objects']),len(z['mats']),len(z['images']),flush=True)
 assert h==sha(p.read_bytes());return ret
def compare(a,b):
 v=a['objects'];w=b['objects'];dd={'missing':sorted(v.keys()-w.keys()),'extra':sorted(w.keys()-v.keys())}
 for lab,fields in [('topology',['topology','vertices']),('polygons',['polygon_hash','vertices']),('uv_corner',['per_corner_hash']),('materials',['material_signatures']),('assignment',['assignment']),('render_uv',['first'])]:
  dd[lab]=sorted([k for k in set(v)&set(w) if any(v[k][j]!=w[k][j]for j in fields)])
 dd['uv']={k:sorted([n for n in set(v[k]['uv'])|set(w[k]['uv']) if v[k]['uv'].get(n,{}).get('signature')!=w[k]['uv'].get(n,{}).get('signature')])for k in set(v)&set(w)}
 dd['uv']={k:t for k,t in dd['uv'].items()if t}
 dd['identical_image_bytes_and_colorspace']=sorted(sig(a)for a in a['images'].values())==sorted(sig(a)for a in b['images'].values())
 return dd

sys.path.insert(0,str(P/'Tools'));sys.path.insert(0,str(F))
import b16,uv16,island16
def packstats(x):
 out={'missing_render_uv':[],'degenerate':{},'outside':{},'flipped':{},'total_tris':0}
 for k,row in x['objects'].items():
  sel=row['first'];out['total_tris']+=row['triangles']
  if not sel:out['missing_render_uv'].append(k);continue
  for j,code in [('degenerate','degenerate'),('outside_01','outside'),('negative_uv','flipped')]:
   if row['uv'][sel][j]:out[code][k]=row['uv'][sel][j]
 return out
def verify16(s,o,label='D1',motion=False):
 old=json.loads((P.parent/'V53.15/Bridge/C115.json').read_text('utf8'))
 fresh=audit_scene(s);delta=compare(old,fresh)
 uv=uv16.verify(s)
 tris=np.load(P/'Temp/uvtri.npy');q=island16.pairs(tris)
 v=uv16.det2(tris)
 arr=np.array([r['KS_Bake16']for r in uv.values()])
 occ=float(v.sum()*.5)
 report=dict(status=label,source_hash=sha(Path(bpy.data.filepath).read_bytes()),blender=bpy.app.version_string,bakedUV='KS_Bake16',objects=len(uv),triangles=len(tris),missing_bake_uv=len(fresh['objects'])-len(uv),UV_area=occ,overlap_pairs=int(q.shape[1]),degenerate=int(arr[:,1].sum()),flipped=int(arr[:,2].sum()),outside=int(arr[:,3].sum()),bounds=[float(tris.min()),float(tris.max())],c1_render=packstats(old),derived_render=packstats(fresh),still=uv)
 comparekeys=['materials','polygons','topology','assignment','render_uv','identical_image_bytes_and_colorspace']
 for k in comparekeys:report[k]=delta[k]
 report['modified_legacy_uv']={k:[n for n in names if n not in ['KS_Bake16','C1_PMX_ref']]for k,names in delta['uv'].items()if set(names)-{'KS_Bake16','C1_PMX_ref'}}
 report['materials_total']=len(fresh['mats']);report['imgs_total']=len(fresh['images'])
 ob=o['0940'];m=ob.data;pm=np.empty((len(m.loops),2),'f');prior=pm.copy()
 m.uv_layers['PMX_UV'].data.foreach_get('uv',pm.ravel());m.uv_layers['C1_PMX_ref'].data.foreach_get('uv',prior.ravel())
 err=np.linalg.norm(pm-prior,axis=1)
 report['coat_uv_restored']=fresh['objects']['0940']['per_corner_hash']['C1_PMX_ref']==old['objects']['0940']['per_corner_hash']['PMX_UV']
 report['coat_uv_edits']={'count':int((err>0).sum()),'max':float(err.max()),'indices':np.flatnonzero(err).tolist()}
 print('summary',[(k,v) for k,v in report.items() if k not in ('still','c1_render','derived_render','render_uv')],flush=True)
 print('original and derived rendering uv',[(len(r['missing_render_uv']),len(r['degenerate']),len(r['outside'])) for r in (report['c1_render'],report['derived_render'])],flush=True)
 if motion:
  times={}
  for i in range(172):
   s.frame_set(i);dg=bpy.context.evaluated_depsgraph_get()
   me=ob.evaluated_get(dg).data;me.calc_loop_triangles()
   ix=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',ix.ravel())
   row={}
   for ch in ('PMX_UV','KS_Bake16'):
    p=np.empty((len(me.loops),2),'f');me.uv_layers[ch].data.foreach_get('uv',p.ravel())
    z=uv16.det2(p[ix].astype('d'))
    row[ch]=[int(sum(abs(z)<1.e-11)),int(sum(z< -1.e-11))]
   times[i]=row
  report['motion_coat']=times
  print('coat motion min,max',[(k,np.vstack([a[k]for a in times.values()]).max(0))for k in ('PMX_UV','KS_Bake16')],flush=True)
 (F/f'uv16_{label}.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
 (F/f'uv16_{label}_fields.json').write_text(json.dumps(fresh,ensure_ascii=False,indent=1),'utf8')
 return report
if __name__=='__main__':
 if 'trial' in sys.argv:
  s,o,_=b16.get15('C1')
  from inner16 import apply as trim
  trim(s,o);print(uv16.apply(s,o),flush=True)
  verify16(s,o,'trial',False)
 else:
  s,o,_=b16.get16('D1');verify16(s,o,'D1','motion' in sys.argv)

