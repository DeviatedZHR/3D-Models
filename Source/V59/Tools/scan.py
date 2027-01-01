from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
meta=json.loads((base/'Audit'/('build-'+tag+'.json')).read_bytes())
assert meta['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
m=evaluate(obj('0010')).data
ids=sorted({i for p in m.polygons if p.material_index==1 for i in p.vertices})
out={}
exec(tool('camera'))
track0=json.loads((base/'Audit/scan-D2.json').read_bytes()) if tag.startswith('U1') else None
if track0:
 paths=prepare(meta,track0)
 nt=obj('0010').data.materials[0].node_tree
 assert {n.name:n.object.name for n in nt.nodes if n.type=='TEX_COORD' and n.object}==meta['mapped']

for i in range(N:=len(meta['notes'])):
 s.frame_set(first+i);update()
 ob=evaluate(obj('0010'));m=ob.data;eye=np.array(ob.matrix_world@avg([m.vertices[j].co for j in ids]))
 rig=evaluate(ks)
 b=rig.pose.bones['DEF-Head'];k=rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()
 aim=k.to_quaternion()@fwd
 item=dict(eye=eye.tolist(),face=[round(math.degrees(atan2(aim.x,-aim.y)),3),round(math.degrees(-math.asin(aim.z)),3)],
  focus=list(k@Vector((0.,-.072,1.515))), keys={v.name:v.value for v in obj('0010').data.shape_keys.key_blocks if v.name in ['Blink','HappyLid','LookLeft','LookRight','Joy','LookUp','LookDown','Smile']})
 if track0:
  item['cams']={}
  for v,n in meta['cameras'].items():
   co=evaluate(bpy.data.objects[n])
   l,q,d=shot(i,v)
   item['cams'][v]=[list(co.location),list(co.rotation_quaternion),co.data.lens]
   assert (l-co.location).length<.0001 and abs(q.dot(co.rotation_quaternion))>.99999 and abs(d-co.data.lens)<.003,(v,i,d,co.data.lens)
  last=track0[str(first+i)]
  assert max(abs(v-last['keys'][k])for k,v in item['keys'].items())<.0001
  assert (Vector(last['focus'])-Vector(item['focus'])).length<.0001
  item['mask_error_mm']=max((evaluate(bpy.data.objects[ob]).matrix_world.translation-(k@Vector((0.,0.,1.56 if ob.endswith('0') else 0.)))).length*1000 for ob in set(meta['mapped'].values()))
 out[str(first+i)]=item
 if i%48==0:print(i,item,flush=True)
(base/'Audit'/('scan-'+tag+'.json')).write_text(json.dumps(out,indent=1),'utf8')
