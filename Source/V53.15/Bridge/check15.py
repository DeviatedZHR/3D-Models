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
    (F/('quad_diagnostics_'+sc['trial']+'.json')).write_text(json.dumps(mark),'utf8')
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
if __name__=='__main__':
 baseline=read('V53.14',['B1'])[0]
 (F/'originalB1.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=1),'utf8')
 if 'baseline'not in sys.argv:
  control,cand=read('V53.15',['B1','C1'])
  for m in (control,cand):(F/(m['trial']+'15.json')).write_text(json.dumps(m,ensure_ascii=False,indent=1),'utf8')
  dif={'source_to_control':compare(baseline,control),'control_to_candidate':compare(control,cand)}
  print(dif,flush=True)
  (F/'changes15.json').write_text(json.dumps(dif,ensure_ascii=False,indent=1),'utf8')

