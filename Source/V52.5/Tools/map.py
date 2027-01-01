"""Export accessory indices, vertex data and 3D projection for overlay contours."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
import check
load(dst)
b=json.loads((D/'Audit/build.json').read_bytes())
a=json.loads((D/'Audit/check.json').read_bytes())
assert sha(dst)==a['blend']==b['sha256']
assert all(sha(D/f)==digest for f,digest in b['inputs'].items())
records={};table={};proj={}
for sc in B.scenes:
 k=sc['trial']
 if k=='RH21':
  arm=next(o for o in sc.objects if o.type=='ARMATURE')
  for ob in sc.objects:
   if 'id524'not in ob:continue
   n=ob['id524'];m=ob.data
   pts=np.asarray([v.co[:] for v in m.vertices],'<f4')
   m.calc_loop_triangles();tris=np.array([v.vertices[:] for v in m.loop_triangles],'<i4')
   g=[v.name for v in ob.vertex_groups];wt=np.zeros((len(pts),len(g)),dtype='<f4')
   for v in m.vertices:
    for r in v.groups:wt[v.index,r.group]=r.weight
   deform=[j for j,w in enumerate(g) if w in arm.data.bones]
   assert np.max(np.abs(wt[:,deform].sum(axis=1)-1))<3e-6
   data=dict(position=pts,faces=tris,weights=wt,loops=np.asarray([l.vertex_index for l in m.loops],'<i4'))
   for uv in m.uv_layers:data['uv_'+uv.name]=np.asarray([r.uv[:]for r in uv.data],'<f4')
   if n=='Metal':
    data.update(H0_source=np.asarray(m['H0_source']),H0_copy=np.asarray(m['H0_copy']),parts=np.asarray([m.attributes['H21_part'].data[t.polygon_index].value for t in m.loop_triangles]))
   else:data.update(mask=np.asarray([r.value for r in m.attributes['H0_Mask'].data],'<f4'))
   for key,r in data.items():records[n+'_'+key]=r
   table[n]=dict(mesh=m.name,old=ob['source_ids'],vertices=len(pts),triangles=len(tris),groups=g,skin=deform,slots=[u.name for u in m.materials],parts=m.get('part_names',''),anchor_vertices=0 if n=='Metal'else int(wt[:,g.index('524_Anchor')].sum()))
 if k[0]!='R':continue
 C.window.scene=sc;camera(sc,'match');C.view_layer.update()
 dg=C.evaluated_depsgraph_get()
 r=sc.render;cam=sc.camera
 mat=np.array(cam.calc_matrix_camera(dg,x=r.resolution_x,y=r.resolution_y)@cam.matrix_world.inverted())
 mesh=check.meshdata(sc)
 for i in sorted((check.OLD_METAL if k=='RH0'else {'Metal'})|check.RIBBONS|{'0937','0940','Dress'}):
  p,f=mesh[i]
  q=p@mat[:3,:3].T+mat[:3,3]
  q[:,0]=(q[:,0]+1)*570;q[:,1]=(1-q[:,1])*525
  tr=q[f]
  proj[k+'_'+i]=tr[(tr[:,:,0].max(1)>=0)&(tr[:,:,1].max(1)>=0)&(tr[:,:,0].min(1)<=1140)&(tr[:,:,1].min(1)<=1050)]
np.savez_compressed(D/'Temp/planes.npz',**proj)
np.savez_compressed(D/'Mapping/Rest.npz',**records)
dump(D/'Mapping/handoff.json',dict(version='V52.5',parent=b['source'],blend=b['sha256'],scenes=b['scenes'],default='RH21',body='G0',collar='G2',material='V52.3 satin',bones=156,panels=table,coordinates='Blender rest object space, metres. Zero-based indices. Metal replaces 0957/0969/0970. H0_source and H0_copy map the arch vertices. 0948/0949/0950 use V52.4 topology, new white roots and H0_Atlas + H0_Mask. Never reuse pre-524 indices.',protection='Keep 524_Anchor and 524_Hem, 0943 / 0974 seam connections. U is a static pose with extra keys, not a second rest mesh.',old_cache_valid=False,transfer='Rebuild runtime + simulation streams, skin and contacts on shape change. Do not reuse prior motion caches.',release={'M':'static candidate','C':'three static accessory BVH checks only','R':'not exported'},dynamics=False))
print(table,flush=True)

