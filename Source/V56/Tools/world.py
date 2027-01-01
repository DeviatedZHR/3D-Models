from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
def inspect():
 out={}
 for key in ('0937','0938','0939','0940','0943'):
  o=evaluate(get(key))
  if o.data.shape_keys:
   for n in o.data.shape_keys.key_blocks:out[key+n.name]=n.value
  for n in o.modifiers:
   if False:
    for k,v in n.items():
     if type(v)==float:out[key+n.name+' / '+k]=v
 for x in list(bpy.data.node_groups)+list(bpy.data.objects)+list(bpy.data.shape_keys):
  if not x.animation_data:continue
  for f in x.animation_data.drivers:
   D=f.driver
   if any(t.id==ks and t.transform_space=='WORLD_SPACE' for v in D.variables for t in v.targets):
    v=[(a.name,t.bone_target,t.transform_type)for a in D.variables for t in a.targets]
    out[x.name+' / '+f.data_path+' '+str(v)[:110]]=f.evaluate(870)
 return out
sample(870)
for key in ('0937','0938','0939','0940','0943'):
 o=get(key);print(key,[(n.name,n.type) for n in o.modifiers])
a=inspect()
carrier.delta_rotation_euler[2]=radians(105.)
carrier.delta_location=(1.45,-1.,0.)
sample(870);b=inspect()
print('diff',len(a),flush=True)
for k,v in a.items():
 if abs(v-b[k])>1.e-5:print(k,round(v,4),round(b[k],4))
print('world')
for k in set(x for x in a if ' / ' in x):print(k)
for g in bpy.data.node_groups:
 if g.users==0 or g.type!='GEOMETRY':continue
 for n in g.nodes:
  if n.bl_idname=='GeometryNodeObjectInfo' and n.transform_space=='ORIGINAL':print('absolute',g.name,n.label,str(n.inputs[0].default_value))
