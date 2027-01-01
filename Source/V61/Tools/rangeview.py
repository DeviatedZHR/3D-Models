from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
m=json.loads((base/('Audit/build-'+tag+'.json')).read_bytes())
assert m['sha256']==hashlib.sha256(path.read_bytes()).hexdigest() and tag.startswith('D')
ob=bpy.data.objects[m['cameras']['full']];rows={}
obs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
print('objects',len(obs),flush=True)
frames=range(5400,5652) if 'all'in args else sorted(set(list(range(5400,5652,7))+[5468,5469,5545,5546,5651]))
for f in frames:
 sample(f);cam=evaluate(ob);dg=bpy.context.evaluated_depsgraph_get()
 mat=cam.calc_matrix_camera(dg,x=840,y=960,scale_x=1,scale_y=1)@cam.matrix_world.inverted()
 margin=np.full(4,9999.)
 for o in obs:
  eq=o.evaluated_get(dg);me=eq.data
  if not len(me.vertices):continue
  v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel())
  p=np.array(mat@eq.matrix_world,dtype='f');ndc=v@p[:,:3].T+p[:,3]
  xy=ndc[:,:2]/ndc[:,3:4];a,b=xy.min(0);c,d=xy.max(0)
  margin=np.minimum(margin,[420*(1+a),420*(1-c),480*(1-d),480*(1+b)])
 rows[f]=dict(margin=margin.round(2).tolist(),camera=[list(cam.matrix_world.translation),list(cam.matrix_world.to_quaternion()),cam.data.lens])
 if f%42==0:print(f,np.min([v['margin']for v in rows.values()],0),flush=True)
margins=np.array([v['margin']for v in rows.values()])
print('min',margins.min(0),np.array(list(rows))[margins.argmin(0)],flush=True)
(base/'Audit'/(('framing-' if 'all'in args else 'probe-')+tag+'.json')).write_text(json.dumps(dict(source=m['sha256'],shots=rows),indent=1),'utf8')
assert margins.min()>0.
