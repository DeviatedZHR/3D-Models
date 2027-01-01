from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
load(dst)
build=json.loads((D/'Audit/build.json').read_bytes())
report=json.loads((D/'Audit/check.json').read_bytes())
assert build['sha256']==report['blend']==sha(dst)
records={};manifest={};seen=set()
for sc in B.scenes:
 key=sc['trial'];arm=next(o for o in sc.objects if o.type=='ARMATURE')
 if 'H0' in key:continue
 assert not report['stats'][key]['hits']
 for ob in sc.objects:
  if 'id524'not in ob:continue
  srcid=ob['id524'];index=(key[1:3] if srcid=='Metal'else srcid)
  if srcid in ['0948','0949']:
   assert key[-2:] in ob.data.materials[0].name
   assert [n.image.name for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE']==['524 · '+key[-2:]]
  if index in seen:continue
  seen.add(index);m=ob.data
  pts=np.asarray([v.co[:] for v in m.vertices],'<f4')
  m.calc_loop_triangles();tris=np.array([v.vertices[:] for v in m.loop_triangles],'<i4')
  g=[a.name for a in ob.vertex_groups];wt=np.zeros((len(pts),len(g)),dtype='<f4')
  for v in m.vertices:
   for r in v.groups:wt[v.index,r.group]=r.weight
  deform=[k for k,n in enumerate(g) if n in arm.data.bones]
  assert np.max(np.abs(wt[:,deform].sum(axis=1)-1))<3e-6
  data=dict(position=pts,faces=tris,weights=wt)
  if srcid!='Metal':
   data.update(uv=np.asarray([v.uv[:]for v in m.uv_layers['Ink'].data],'<f4'),loops=np.asarray([l.vertex_index for l in m.loops],'<i4'))
  for n,r in data.items():records[index+'_'+n]=r
  manifest[index]=dict(mesh=ob.data.name,old=ob['source_ids'],vertices=len(pts),triangles=len(tris),groups=g,skin=deform,slots=[m.name for m in ob.data.materials],bbox_mm=(np.array([pts.min(0),pts.max(0)])*1000).round(3).tolist(),anchor_vertices=0 if srcid=='Metal'else int(wt[:,g.index('524_Anchor')].sum()))
res=dict(version='V52.4',parent=build['source'],blend=build['sha256'],scenes=build['scenes'],selected=None,default='RH3T3',body='G0',collar='G2',material='V52.3 satin',bones=156,panels=manifest,coordinates='Blender rest object space, m, before modifiers, winding as stored, zero based. H1-H3 each replace 0957 0969 0970. 0948 0949 use identical geometry and local ink UVs across T; materials from T1 exemplar only.',protection='Keep 524_Anchor root and 524_Hem. Old 0948 corrective nodes do not carry to new topology. Retain seam routing 0943 / 0974 and redo all contact calibration pre-animation.',old_cache_valid=False,transfer='Rebuild native-to-runtime and simulation indices. No direct vertex substitution for replaced IDs. Recompute deformation, contact and shading.',release={'M':'static candidate only','C':'rest BVH only','R':'not exported'},dynamics=False)
(D/'Mapping').mkdir(exist_ok=True)
dump(D/'Mapping/handoff.json',res);np.savez_compressed(D/'Mapping/Rest.npz',**records)
print([(n,info['vertices'],info['triangles'])for n,info in manifest.items()])
