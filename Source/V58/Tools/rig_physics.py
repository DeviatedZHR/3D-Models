"""Bake pose-dependent inertia on top of the existing Q1 shared garment modifier and wing rig."""
def physics(seq,data):
 group=next(m.node_group for m in get('Dress').modifiers if m.name.startswith('Q1 · 步幅'))
 nodes={n.label:n for n in group.nodes}
 paths=[[nodes['惯性 · '+name].inputs[k].path_from_id('default_value') for k in range(3)]for name in ['左前','右前','左后','右后']]
 tension=nodes['侧向负荷'].inputs[0].path_from_id('default_value')
 results=[]
 for row,d in zip(seq,data):
  offsets,wing,stats=proxy(d)
  curves={paths[k][axis]:offsets[:,k,axis,None]for k in range(4)for axis in range(3)}
  curves[tension]=d['waist'][:,None]
  strip_action(group,'T1 · 衣摆 / '+row['name'],curves,row['start'])
  feather=chair_cloth(d) if 'sit' in d else {}
  for name,angles in wing.items():
   b=ks.pose.bones[name];g=b.bone.matrix_local.to_quaternion()
   if 'sit' in d:
    angles[:,0]+=(.39 if '-D.' in name else .27)*d['sit']
    angles[:,1]+=(-.12 if name.endswith('.L') else .12)*d['sit']
   feather[b.path_from_id('rotation_quaternion')]=[tuple(g.inverted()@Euler(tuple(a),'XYZ').to_quaternion()@g)for a in angles]
  strip_action(ks,'T1 · 羽饰 / '+row['name'],feather,row['start'])
  stats['waist_peak']=float(max(d['waist']))
  results.append(stats)
 return results
