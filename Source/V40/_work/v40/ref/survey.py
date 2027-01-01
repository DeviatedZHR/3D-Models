import os, bpy, json, sys, hashlib, numpy as np, math
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parent;r=p.parents[2]
src={k:r/'References'/(f+'.blend')for k,f in zip('PFS',['Perlica','Endministrator-F','Si-LOD0'])}
src['E']=r/'基石少女-V39.6-分层接触.blend'
for k in src:
 if os.environ.get('REF40_'+k):src[k]=Path(os.environ['REF40_'+k])
def h(b):return hashlib.sha256(b).hexdigest()
def jwrite(key,d):(p/(key+'.json')).write_text(json.dumps(d,ensure_ascii=False,default=str),'utf8')
def cons(o):return [(k.type,getattr(getattr(k,'target',None),'name',''),getattr(k,'subtarget',''),k.mute,round(k.influence,3))for k in o.constraints]
def drivers(o):
 d=getattr(o,'animation_data',None)
 if not d:return []
 return [(c.data_path,c.array_index,c.driver.type,c.driver.expression,[(v.name,v.type,[(getattr(t.id,'name',None),t.data_path,t.bone_target)for t in v.targets])for v in c.driver.variables]) for c in d.drivers]
def vec(v):return np.round(v,6).tolist()
def val(s):
 try:return vec(s.default_value)
 except:return getattr(s.default_value,'name',None) if hasattr(s,'default_value') else None
def tree(T):
 ns=list(T.nodes)
 def node(n):
  o={k:getattr(n,k,None)for k in 'type name label mute operation blend_type space vector_type data_type is_active_output uv_map mode attribute_name interpolation direction_type transform_space convert_from convert_to extension'.split() if hasattr(n,k)}
  o={k:v for k,v in o.items() if v!=False and v!=''}
  if hasattr(n,'image') and n.image:o.update(image=n.image.name)
  if hasattr(n,'node_tree')and n.node_tree:o.update(group=n.node_tree.name)
  if n.type=='VALTORGB':o.update(ramp=[[e.position,vec(e.color)] for e in n.color_ramp.elements])
  o['i']=[[s.name,val(s),*[[ns.index(l.from_node),list(l.from_node.outputs).index(l.from_socket)] for l in s.links if not l.is_muted]]for s in n.inputs]
  o['o']=[[s.name,val(s)] for s in n.outputs]
  return o
 return {'drivers':drivers(T),'nodes':list(map(node,ns))}
def snapshot(k):
 file=src[k];print(k,file,flush=True)
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
 print('active',s.name,flush=True)
 D={'file':file.name,'sha256':h(file.read_bytes()),'scenes':[x.name for x in bpy.data.scenes],'scene':s.name,'scale':s.unit_settings.scale_length,'rig':{},'mesh':{},'objects':{},'img':{},'mat':{},'group':{}}
 for o in s.objects:
  D['objects'][o.name]=[o.type,getattr(o.parent,'name',None),o.parent_type,o.parent_bone,cons(o),drivers(o)]
  if o.type=='ARMATURE':
   D['rig'][o.name]={'drivers':drivers(o.data),'bones':{b.name:[getattr(b.parent,'name',None),b.bone.use_deform,vec(o.matrix_world@b.bone.head_local),vec(o.matrix_world@b.bone.tail_local),cons(b)] for b in o.pose.bones}}
  if o.type!='MESH':continue
  m=o.data;V=m.vertices;nv=len(V);nl=len(m.loops);ng=len(o.vertex_groups);vn=[v.name for v in o.vertex_groups]
  W=Counter();cnt=Counter();peak={};bounds={};tot=np.zeros(nv);maxn=np.zeros(nv,'i')
  sk=m.shape_keys
  for i,v in enumerate(V):
   for g in v.groups:
    if g.weight<=.00001:continue
    n=vn[g.group];cnt[n]+=1;W[n]+=g.weight;peak[n]=max(peak.get(n,0.),g.weight);tot[i]+=g.weight;maxn[i]+=1
  a=np.empty(nl,'i');m.loops.foreach_get('vertex_index',a)
  mats=[x.name if x else None for x in m.materials];b=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',b)
  xx=np.empty(nv*3,'f');V.foreach_get('co',xx)
  uv=[]
  for u in m.uv_layers:
   z=np.empty(nl*2,'f');u.data.foreach_get('uv',z);uv.append([u.name,h(z.tobytes()),h(np.round(z,5).tobytes())])
  mods=[(x.name,x.type,getattr(getattr(x,'object',None),'name',None),x.show_viewport,x.show_render,getattr(x,'levels',None)) for x in o.modifiers]
  D['mesh'][o.name]=dict(v=nv,t=len(m.loop_triangles),l=nl,mats=mats,matcnt=dict(Counter(b.tolist())),mods=mods,hide=o.hide_render,keys=[q.name for q in sk.key_blocks]if sk else [],drv=drivers(sk),w={n:[cnt[n],round(W[n],2),round(peak[n],5)] for n in cnt},uv=uv,top=h(a.tobytes()),co=h(xx.tobytes()),dims=vec(o.dimensions),cn=m.has_custom_normals)
 print('geometry',len(D['mesh']),flush=True)
 for x in bpy.data.images:
  D['img'][x.name]=[x.filepath,vec(x.size),x.colorspace_settings.name,x.alpha_mode,h(x.packed_file.data) if x.packed_file else None]
 for t in bpy.data.materials:
  if t.node_tree:D['mat'][t.name]=tree(t.node_tree)
 for t in bpy.data.node_groups:
  if t.type=='SHADER':D['group'][t.name]=tree(t)
 jwrite(k,D);print('done',k,flush=True)
if __name__=='__main__':
 for k in sys.argv[-1]:snapshot(k)
