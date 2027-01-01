"""Boundary-aware reconstruction of cuffs, shoes, stockings, jewellery and feather ribbons."""
import bmesh,numpy as np,bpy
def arr(x,field='co',c=3,d='f'):
 v=np.empty((len(x),c),d);x.foreach_get(field,v.ravel());return v
def bridge(o,ang=0.42,shape=.83):
 m=o.data
 if not len(m.polygons):return
 # Preserve per-corner split shading across hard edges and texture borders.
 xyz=arr(m.vertices)
 count=len(m.polygons);oldtri=len(m.loops)-2*count
 if m.has_custom_normals:
  loop=arr(m.loops,'vertex_index',1,'i').ravel()
  n=arr(m.corner_normals,'vector')
  old=np.zeros_like(xyz);old[loop]=n
  split={int(j) for j in loop[np.linalg.norm(n-old[loop],axis=1)>.0001]}
  normals={}
  if split:
   for f in m.polygons:
    for i in f.loop_indices:
     j=loop[i]
     if j in split:normals.setdefault(j,[]).append((np.array(f.normal),n[i]))
 else:old=None
 bm=bmesh.new();bm.from_mesh(m)
 bm.normal_update()
 fs=[f for f in bm.faces if len(f.verts)==3 and f.calc_area()>1e-13]
 bmesh.ops.join_triangles(bm,faces=fs,cmp_seam=True,cmp_sharp=True,cmp_uvs=True,cmp_vcols=True,cmp_materials=True,angle_face_threshold=ang,angle_shape_threshold=shape)
 if len(bm.faces)==count:bm.free();return
 bm.to_mesh(m);bm.free();m.update()
 assert np.array_equal(arr(m.vertices),xyz) and len(m.loops)-2*len(m.polygons)==oldtri,o.name
 if old is not None:
  loop=arr(m.loops,'vertex_index',1,'i').ravel();ns=old[loop].copy()
  if normals:
   for f in m.polygons:
    for i in f.loop_indices:
     if loop[i] in normals:ns[i]=max(normals[loop[i]],key=lambda z:z[0]@np.array(f.normal))[1]
  m.normals_split_custom_set(ns.tolist())
 return count-len(m.polygons)
def apply(sc,ob,complete=True):
 report={}
 for n,o in sorted(ob.items()):
  if n in '0948 0949 0950 0009 0010 0012 0422 0423 0538 0539 0540 0937 0938 0939 0940 0943 0974 0972 0973 Dress Cascade Turn Middle Metal Seat Pin'.split():continue
  if n in ('0000','0954') or len(o.data.vertices)<28:continue
  soft=n in '0959 0960 0941 0942 0935 0936 0948 0949 0950'.split()
  cnt=bridge(o,.41 if soft else .23,.84 if soft else .61)
  if cnt:report[n]=cnt
 if complete:
  import body12
  ar=next(o for o in sc.objects if o.type=='ARMATURE')
  for n in ('0959','0960'):body12.knee(ob[n],ar)
  ornament(ob['0953'],ar)
 return report
def ornament(o,ar):
 # Let the side chain clear the jacket as the sleeve draws the waist upwards.
 import sleeve12,body12
 p=body12._base(o);x,y,z=p.T
 w=body12.smooth((y+113)/53.)*body12.smooth((z-989)/59.)*body12.smooth((-x-63.)/42.)
 d=np.zeros_like(p);d[:,0]=-11.8*w
 sleeve12.bind(bpy.context.scene,ar,o,'外套侧链抬臂',p,d,'R','raise')
 d[:,0]=-2.8*w
 sleeve12.bind(bpy.context.scene,ar,o,'外套侧链平举',p,d,'R','level')
 d[:,0]=-3.5*body12.smooth((-y-30)/70.)
 d[:,2]=-3.8*body12.smooth((-y-30)/70.)
 sleeve12.bind(bpy.context.scene,ar,o,'外套侧链前伸',p,d,'R','cross')
 d=body12.smooth((z-977.)/88.)[:,None]*np.array([-9.,0.,-12.])
 body12._set(o,ar,'外套侧链屈髋','DEF-Thigh_1.R',p,d,'min(1,max(0,(-bend-.19)/.84))')
