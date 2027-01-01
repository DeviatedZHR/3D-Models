from pathlib import Path
import bpy,sys,numpy as np,json
p=Path(__file__).resolve().parent
for src,n in [('Full','returned'),('Keystone','standing'),('Keystone','plain')]:
 bpy.ops.wm.open_mainfile(filepath=str(p/'fitR.blend'),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.frame_set(1)
 objs={o.name:o for o in s.objects if o.name.startswith('Game_')or o.name=='Keystone'}
 for key,o in objs.items():o.name='old'+key
 with bpy.data.libraries.load(str(p/(src+'Raw.blend')),link=False)as(a,b):b.objects=list(objs)
 for o in b.objects:s.collection.objects.link(o)
 errs=[];restore=[]
 for key,o in objs.items():
  c=s.objects[key]
  if c.type=='MESH':
   u=o.data;v=c.data
   if len(u.vertices)!=len(v.vertices)or len(u.polygons)!=len(v.polygons):print('MISMATCH',key,len(u.vertices),len(v.vertices),len(u.polygons),len(v.polygons),flush=True)
   if len(u.uv_layers) and len(u.loops)==len(v.loops):
    x=np.array([k.uv[:]for k in u.uv_layers.active.data]);y=np.array([k.uv[:]for k in v.uv_layers.active.data]);errs.append((float(np.max(abs(x-y))),key))
   if n!='plain':
    c.visible_diffuse=o.visible_diffuse;c.visible_glossy=o.visible_glossy;c.visible_shadow=o.visible_shadow
    assert len(u.materials)==len(v.materials),(key,list(u.materials),list(v.materials))
    for j,m in enumerate(u.materials):v.materials[j]=m
    for a in u.attributes:
     if a.name in v.attributes or a.name.startswith('.')or a.name in ('position','sharp_face','sharp_edge','material_index','custom_normal','edge_crease'):continue
     if a.data_type not in ('FLOAT','FLOAT_COLOR','BYTE_COLOR','FLOAT_VECTOR','FLOAT2','INT','BOOLEAN'):continue
     typ,dim={'FLOAT_VECTOR':('vector',3),'FLOAT2':('vector',2),'FLOAT_COLOR':('color',4),'BYTE_COLOR':('color',4)}.get(a.data_type,('value',1))
     b=v.attributes.new(a.name,a.data_type,a.domain);x=np.empty(len(a.data)*dim,'f' if a.data_type not in ('INT','BOOLEAN')else 'i' if a.data_type=='INT'else '?')
     if len(a.data)!=len(b.data):continue
     a.data.foreach_get(typ,x);b.data.foreach_set(typ,x);restore.append((key,a.name))
  o.user_remap(c)
 for o in objs.values():bpy.data.objects.remove(o,do_unlink=True)
 print(n,'uvDelta',sorted(errs,reverse=True)[:5],'custom',len(restore),restore[:5])
 from mathutils import Matrix
 bpy.data.orphans_purge(do_recursive=True)
 # Convert the two shader spaces from the original Y bind axis to the imported bone basis.
 rig=s.objects['Keystone'];rig.data.pose_position='REST';s.frame_set(1);bpy.context.view_layer.update()
 X=json.loads((p/'helpers.json').read_text('utf8'))
 for name in ['37 · 头部光照基准','发丝光带 · 坐标']:
  o=s.objects[name];o.matrix_world=Matrix(X[name])
 bpy.context.view_layer.update();rig.data.pose_position='POSE'
 s.frame_set(701 if src=='Full'else 1);s.objects['Keystone'].hide_set(True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p/(n+'.blend')),compress=True,relative_remap=False)

