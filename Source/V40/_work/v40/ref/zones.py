"""Render diagnostic views with blue to amber per-vertex skin labels on source geometry."""
import sys,bpy,numpy as np,math,hashlib,json
from mathutils import Vector,Euler
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from survey import src,jwrite
def data(tag):
 bpy.ops.wm.open_mainfile(filepath=str(src[tag]),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
 dg=bpy.context.evaluated_depsgraph_get()
 D=json.loads((p/('weights'+tag+'.json')).read_text());result={};cohort={};views=[]
 for k,v in D['wl'].items():
  o=s.objects[k];idx={g.name:g.index for g in o.vertex_groups}
  weights=np.zeros((len(o.data.vertices),len(o.vertex_groups)),dtype='f')
  for u in o.data.vertices:
   for q in u.groups:weights[u.index,q.group]=q.weight
  groups=sorted(v['groups'])
  w=weights[:,[idx[g]for g in groups]]
  if 'face_01_lod0' in k and k.endswith('lod0'):
   result['face']=dict(mapped=groups,h=hashlib.sha256(w.tobytes()).hexdigest(),bone_count=len(groups),no_pos=np.where(w.sum(1)<1.e-5)[0].tolist())
  if not k.startswith('S_actor')or '_lod0'not in k:continue
  w/=np.maximum(w.sum(1),1.e-5)[:,None]
  cohort[k]=[groups,w]
  if not any(z in k for z in ('face_01_lod0','hair_01_lod0','body_01_lod0','cloth_01_lod0','cloth_02_lod0','cloth_03_lod0','cloth_04_lod0')):continue
  mat=o.matrix_world
  co=np.array([(mat@u.co)[:] for u in o.data.vertices]);faces=[tuple(q.vertices)for q in o.data.polygons]
  h='hair_01_lod0'in k
  if tag=='E':continue
  if h:
   part=next(v for n,v in D['parts'].items()if n.startswith('hair'))
   lab={b:i for i,g in enumerate(sorted(part['chains'].values(),key=lambda d:d['root'][1]))for b in g['bones']}
   colors=[(.14,.56,.75),(.21,.82,.69),(.28,.36,.76),(.93,.43,.16),(.87,.23,.24),(.87,.42,.65),(.54,.29,.86),(.22,.66,.91),(.61,.76,.22),(.29,.72,.55),(.86,.75,.23)]
   rgb=np.array([colors[lab[g]%len(colors)]if g in lab else(.105,.16,.24)for g in groups])
   color=w@rgb;z=np.sum(w[:,[i for i,g in enumerate(groups)if g in lab]],axis=1)
   grad=(1.-z[:,None])*np.array([.035,.095,.22])[None,:]+z[:,None]*np.array([.91,.45,.12])[None,:]
  else:
   color=grad=np.tile([.18,.22,.28],(len(co),1))
  views.append((k,co,faces,color,grad))
 jwrite('zones'+tag,result)
 if tag=='E':return
 # Internal source mesh coordinates are in local rest orientation. Use full converted coordinates.
 for k,X,F,*_ in views:print(k,X.min(0).round(4),X.max(0).round(4))
 ds=bpy.data.scenes.new('Rig diagnostics');bpy.context.window.scene=ds
 world=ds.world=bpy.data.worlds.new('Diagnostic world');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.012,.025,.043,1)
 ds.render.engine='CYCLES';ds.cycles.device='CPU';ds.cycles.samples=3;ds.cycles.max_bounces=1;ds.cycles.use_denoising=False
 ds.render.resolution_percentage=100;ds.render.resolution_x=316;ds.render.resolution_y=358;ds.render.image_settings.file_format='PNG';ds.render.image_settings.color_mode='RGB'
 ds.view_settings.view_transform='Standard'
 cam=bpy.data.objects.new('Rig Lens',bpy.data.cameras.new('Rig Lens'));ds.collection.objects.link(cam);ds.camera=cam;cam.data.type='ORTHO'
 mat=bpy.data.materials.new('Weight / Hue');mat.use_nodes=True;t=mat.node_tree;t.nodes.clear()
 def add(s):return t.nodes.new('ShaderNode'+s)
 out=add('OutputMaterial');em=add('Emission');mult=add('MixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.
 attr=add('VertexColor');attr.layer_name='group';geo=add('NewGeometry');dot=add('VectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.5,-.52,.69)
 rm=add('MapRange');rm.inputs[1].default_value=-1;rm.inputs[2].default_value=1;rm.inputs[3].default_value=.24;rm.inputs[4].default_value=1.
 link=t.links.new
 for a,b in [(attr.outputs[0],mult.inputs[1]),(geo.outputs[1],dot.inputs[0]),(dot.outputs[1],rm.inputs[0]),(rm.outputs[0],mult.inputs[2]),(mult.outputs[0],em.inputs[0]),(em.outputs[0],out.inputs[0])]:link(a,b)
 for k,X,F,C,G in views:
  if 'cloth'in k and tag=='F'and k.endswith('04_lod0'):continue
  m=bpy.data.meshes.new(k);m.from_pydata(X.tolist(),[],F);m.update();m.materials.append(mat)
  for h,v in [('group',C),('gradient',G)]:
   cc=m.color_attributes.new(h,'FLOAT_COLOR','POINT')
   cc.data.foreach_set('color',np.column_stack([v,np.ones(len(X))]).astype('f').ravel())
  m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
  ob=bpy.data.objects.new(k,m);ds.collection.objects.link(ob)
 H=next(X for k,X,*_ in views if 'hair'in k);a=H.min(0);b=H.max(0);target=Vector((a+b)*.5)
 cam.data.ortho_scale=max((b-a)*[1.2,1.24,1.08])
 for mode,az in [('group',0),('group',90),('group',180),('gradient',-40)]:
  attr.layer_name=mode
  R=Euler((math.radians(90),0,math.radians(az))).to_matrix();cam.matrix_world=R.to_4x4();cam.location=target+R@Vector((0,0,2))
  ds.render.filepath=str(p/('zones'+tag+str(az)+'.png'));bpy.ops.render.render(write_still=True,scene=ds.name)
for k in 'PFE':data(k)
