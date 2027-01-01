from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
ob=obj('0009');g=next(n.node_tree for n in ob.data.materials[0].node_tree.nodes if n.label.startswith('按 E2'))
nn=next(n for n in g.nodes if n.type=='ATTRIBUTE')
print('attr',nn.attribute_name,'count',len(ob.data.vertices))
for o in s.objects:
 if o.type=='MESH' and ob.data.materials[0].name in o.data.materials:
  print(o.name,list(o.data.attributes.keys())[:16],o.bound_box[0][:],o.bound_box[6][:])
  a=o.data.attributes.get(nn.attribute_name)
  print('evaluated',list(evaluate(o).data.attributes.keys()))
  if '0972' in o.name:
   print('texspace',o.data.texspace_location[:],o.data.texspace_size[:])
   p=np.array([v.co for v in o.data.vertices]);print('bounds',p.min(0),p.max(0))
   for x in [.01,.06,.08,.1,.115,.126,.135]:
    u=p[(abs(p[:,0]-x)<.006)&(p[:,1]<0)&(p[:,2]>1.26)]
    if len(u):print(x, sorted([(round(y,4),round(z,4)) for xx,y,z in u if z>1.334])[:24])
o=get('Dress');print('Dress',list(o.data.attributes.keys()),list(o.data.uv_layers.keys()))
print('Dress UV',[(n.label,n.uv_map)for n in o.data.materials[0].node_tree.nodes if n.type=='UVMAP'])
for uv in o.data.uv_layers:
 a=np.array([v.uv for v in uv.data]);print(uv.name,a.min(0),a.max(0))
for v in o.data.vertices:
 if abs(v.co.z-.84)<.028 and v.co.x>=0 and v.co.y<0 and v.index%4==0:
  i=next(i for i,l in enumerate(o.data.loops) if l.vertex_index==v.index)
  print('cut',v.index,np.round(v.co[:],4),np.round(o.data.uv_layers['Cut'].data[i].uv[:],4))
print('material uses',[(k.name,k.users) for k in bpy.data.materials if '肌肤 · 软分界.001' in k.name or '深蓝人字纹' in k.name])
