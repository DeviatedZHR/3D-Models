import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from initweb import *
bucket={};report=[]
for im in bpy.data.images:
 if not im.packed_file or not im.name.startswith(('31 · Material_','T_actor_endminf_face')):continue
 key=1 if 'upper' in im.name else 2 if 'lower'in im.name else 3
 (base/f'{key}.png').write_bytes(im.packed_file.data)
def kind(o,m,slot):
 if o.name.startswith('S_actor_endminf_face'):return {0:3,1:4,6:7}.get(slot,5)
 if o.name.startswith('眼睫'):return 6
 if o.name.startswith(('手掌与前臂','双腿 · 原始轮廓','锁骨 · 光泽','肩颈 · 挂领内侧','S_actor_endminf_body_01_lod0')):return 8
 if o.name.startswith('银发'):return 2 if '刘海' in m.name else 11 if '内层' in m.name else 1
 if '光羽' in m.name or o.name.startswith(('碎光','尾翼','流光','碎片')):return 10
 if o.name.startswith('31 · '):return {'sleeve':0,'cuff':0,'hood':0,'coat':0,'sock':14,'metal':9,'leather':13,'sole':15,'silk':12,'ribbon':12,'linen':16,'dress':16,'inset':17,'lace':16,'collar':16}[m.name.split('/')[-1].strip()]
 if any(x in m.name for x in ['深海','夜蓝']):return 0
 return 9
def gather(o,mesh,W):
 if not len(mesh.polygons)or not len(mesh.materials):return
 xyz=data(mesh.vertices,'co',3)@W[:3,:3].T+W[:3,3]
 if np.abs(xyz[:,0]).max()>.62 or xyz[:,2].max()>1.71 or xyz[:,2].min()<-.03:
  print('omit',o.name,xyz.min(0),xyz.max(0));return
 mesh.calc_loop_triangles();tri=mesh.loop_triangles
 split=norm(data(mesh.corner_normals,'vector',3)@np.linalg.inv(W[:3,:3]))
 ids=data(tri,'material_index',1,'i').ravel()
 loops=data(tri,'loops',3,'i');verts=data(tri,'vertices',3,'i')
 for slot in np.unique(ids):
  m=mesh.materials[slot];k=kind(o,m,slot)
  t=1 if '31 · 上装' in m.name else 2 if '31 · 下装' in m.name else 3 if k==3 else 0
  z=ids==slot
  vl=loops[z].ravel();vt=verts[z].ravel()
  luv=mesh.uv_layers.active if t or k==4 else None
  uv=data(luv.data,'uv',2)[vl] if luv else np.zeros((len(vl),2))
  if t==3: print('faceuv',o.name,luv.name,uv.min(0),uv.max(0))
  if k==7 and mesh.attributes.get('29Canthus'):uv[:,0]=data(mesh.attributes['29Canthus'].data,'value',1)[vt,0]
  if t and ((uv<-.0001).any() or (uv>1.0001).any()):print('uvext',m.name,uv.min(0),uv.max(0))
  uv=np.clip(uv,0,1)
  key=np.column_stack((vt,np.rint(uv*65535),np.rint(split[vl]*127))).astype('i')
  _,first,index=np.unique(key.view('V24').ravel(),return_index=True,return_inverse=True)
  v=vt[first];n=len(v);F=index.reshape(-1,3)
  pt=xyz[v];coords=(pt-[0,0,.84])*[59500,105000,38000]
  assert abs(coords).max()<32767,(o.name,coords.min(0),coords.max(0))
  buf=np.zeros((n,24),'u1')
  def pack(j,a,dtype):
   b=np.ascontiguousarray(np.rint(a),dtype=dtype).reshape((n,-1)).view('u1')
   buf[:,j:j+b.shape[1]]=b
  pack(0,coords,'<i2');pack(6,uv[first]*65535,'<u2');pack(10,split[vl[first]]*127,'i1')
  c=gamma(np.array(m.diffuse_color[:3]))
  em=next((x for x in m.node_tree.nodes if x.type=='EMISSION'),None)if m.node_tree else None
  if em and not em.inputs[0].is_linked:c=gamma(np.array(em.inputs[0].default_value[:3]))
  col=np.tile(c,(n,1))
  if k==10 and mesh.color_attributes.get('Tint'):
   at=mesh.color_attributes['Tint'];col=gamma(data(at.data,'color',4)[v if at.domain=='POINT'else vl[first],:3]*[.54,.56,.81])
  if k in (1,2,11):
   def att(a):return data(mesh.attributes['V32.'+a].data,'vector',3)[v]
   pack(16,norm(att('Tangent')@W[:3,:3].T)*127,'i1')
   pack(19,att('Depth').clip(0,1)*255,'u1')
   pack(22,att('Edge')[:,:2].clip(0,1)*255,'u1')
  if k==8 and o.name.startswith('双腿'):buf[:,19]=255
  if k==6 and slot==2:col[:]=[.89,.883,.965]
  pack(13,col.clip(0,1)*255,'u1')
  report.append([o.name,m.name,k,t,n,len(F)])
  bucket.setdefault((k,t),[]).append((buf,F))
for o in sc.objects:
 if not valid(o) or o.name.startswith('轮廓 · 下颌'):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh()
 gather(o,me,np.array(ev.matrix_world))
 ev.to_mesh_clear()
(base/'log.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
vr=[];tr=[];offset=0;draws=[]
for (k,t),ls in sorted(bucket.items(),key=lambda v:{10:22,2:21}.get(v[0][0],v[0][0])):
 length=0
 for buf,F in ls:vr.append(buf);tr.append(F.ravel()+offset);offset+=len(buf);length+=F.size
 draws.append([k,t,length])
V=np.vstack(vr);I=np.concatenate(tr).astype('<u4')
assert I.max()<len(V)
D=V-np.roll(V,1,axis=0);D[0]=V[0]
DI=np.diff(I,prepend=0).astype('<i4').view('u1').reshape(-1,4)
(base/'data.gz').write_bytes(gzip.compress(D.T.tobytes()+DI.T.tobytes(),5))
meta=dict(verts=len(V),faces=len(I)//3,draws=draws,hash=digest)
(base/'metadata.json').write_text(json.dumps(meta),'utf8')
print(meta,flush=True)

o=next(i for i in sc.objects if i.name.startswith('S_actor_endminf_face'))
m=o.data.materials[1]
lg=open(base/'iris_nodes.txt','w',encoding='utf8')
def pp(*k):print(*k,file=lg)
pp('scene colors',sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.view_settings.gamma)
pp('Material',m.name)
pp(o.matrix_world,[(a.name,a.active_render) for a in o.data.uv_layers])
for k in (-1,1):
 f=[p for p in o.data.polygons if p.material_index==1 and p.center.x*k>0]
 points={}
 for p in f:
  for i in p.loop_indices:
   v=o.data.vertices[o.data.loops[i].vertex_index]
   points[v.index]=([round(a,5) for a in o.matrix_world@v.co],[round(a,5) for a in v.co],[round(a,4) for a in o.data.uv_layers.active.data[i].uv])
 pp('side',k,len(points))
 if points:
  for g in range(2):
   for fn in [min,max]:pp(fn.__name__,fn(points.values(),key=lambda p:p[2][g]))
nodes=list(m.node_tree.nodes)
records=[]
def df(x):
 if hasattr(x,'__len__'): return list(x)
 return x
for i,n in enumerate(nodes):
 d=dict(type=n.type,label=n.label,op=getattr(n,'operation',getattr(n,'blend_type',getattr(n,'interpolation_type',''))),name=n.name)
 if n.type=='VALUE':d['value']=n.outputs[0].default_value
 if n.type=='VALTORGB':d['mode']=n.color_ramp.interpolation
 ins=[]
 for inp in n.inputs:
  if inp.enabled or inp.links:
   if inp.links: v=(nodes.index(inp.links[0].from_node),inp.links[0].from_socket.name)
   else:v=df(getattr(inp,'default_value',None))
   ins.append([inp.name,v])
 d['ins']=ins
 if n.type=='VALTORGB':d['stops']=[[e.position,list(e.color)] for e in n.color_ramp.elements]
 if n.type=='VECTOR_ROTATE':d['rot']=[n.rotation_type,n.invert]
 pp(i,d['type'],d['op'],d['label'],[it[1] for it in ins],d.get('rot',''),d.get('stops',''))
 records.append(d)
(base/'iris_graph.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),encoding='utf8')

lg.close()
