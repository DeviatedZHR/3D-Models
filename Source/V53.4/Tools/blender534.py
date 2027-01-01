import bpy, numpy as np,json,math
from pathlib import Path
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];B=bpy.data;C=bpy.context
d=dict(np.load(D/'Temp/result.npz'));f=d['f'].astype('i');p=d['p'];tag=d['tag'];src=d['src']
file=D/'Blender/基石少女-V53.4-原壳补全.blend'
raw=D.parent/'V53.3/ProbeX/基石少女-小刻网格试套.blend'
assert not file.exists()
def read(o):
 m=o.data
 v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 t=np.empty((len(m.polygons),3),'i');m.loops.foreach_get('vertex_index',t.ravel())
 return v,t
def conflicts(v,t):
 tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
 h=np.array(tree.overlap(tree),int).reshape(-1,2)
 h=h[h[:,0]<h[:,1]];h=h[(t[h[:,0],:,None]!=t[h[:,1],None,:]).all((1,2))]
 print('BVH intersections',len(h),h[:5])
 return len(h)
def material(name,c):
 m=B.materials.new(name);m.diffuse_color=(*c,1);m.roughness=.8;return m
def scene(name):
 sc=B.scenes.new(name)
 sc.frame_start=sc.frame_end=0;sc.frame_set(0);sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='MILLIMETERS'
 return sc
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=C.scene;sc.name='V53.4  01   原壳  /  补全';sc.frame_start=sc.frame_end=0;sc.frame_set(0)
sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='MILLIMETERS'
with B.libraries.load(str(raw),link=False) as (a,b):
 b.objects=['X1 · 对齐原皮肤']
x=b.objects[0]
assert x is not None
x.name='01   X1  ·  原壳存档';sc.collection.objects.link(x);x.location.x=-.53
v0,t0=read(x);n0=len(t0)
assert np.array_equal(t0,d['oldf']) and np.array_equal(v0,(d['oldv']*.001).astype('f'))
assert np.array_equal(v0[t0],(p[f[:n0]]*.001).astype('f'))
assert not conflicts((p*.001).astype('f'),f)
gray=material('01   石膏',(.65,.705,.78));teal=material('02   新增面',(.05,.565,.465));tan=material('03   颈口临时盖',(.85,.54,.24))
x.data.materials.append(gray)
mesh=B.meshes.new('X1 · 原壳坐标锁定 + 连贯补面')
mesh.from_pydata((p*.001).tolist(),[],f.tolist());mesh.update()
assert not mesh.validate(verbose=True)
mesh.materials.append(gray);mesh.materials.append(teal)
mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
mesh.polygons.foreach_set('material_index',(tag>0).astype('i'))
for dom,name,arr in [('POINT','source_vertex',src),('FACE','patch_id',tag),('FACE','source_face',np.where(tag==0,np.arange(len(f)),-1))]:
 attr=mesh.attributes.new(name,'INT',dom);attr.data.foreach_set('value',arr.astype('i'))
uv=mesh.uv_layers.new(name='X1 · 原面 UV')
vuv=np.zeros((3*len(f),2),'f');vuv[:len(d['uv'])]=d['uv'];uv.data.foreach_set('uv',vuv.ravel())
ob=B.objects.new('02   补全  ·  静态',mesh);sc.collection.objects.link(ob);ob.location.x=.53
ob.material_slots[1].link='OBJECT';ob.material_slots[1].material=gray
ob['来源']='V53.3 试套 X1，F000。按坐标合并重合点，原始面序和每个角点的坐标保留。'
ob['状态']='补面为推定造型。无动作驱动，未重展 UV。颈顶 20 边可接头。'
ob['面域']='patch_id 0 原壳  1 肩及躯干  2 腰髋  3 掌指  4 腿足'
def group(o,label,ids):
 g=o.vertex_groups.new(name=label);g.add(np.array(ids).tolist(),1.,'REPLACE');g.lock_weight=True
group(ob,'00  |  X1 已有点',np.where(src>=0)[0])
group(ob,'01  |  仅新增点',np.where(src<0)[0])
group(ob,'02  |  旧壳接缝',np.intersect1d(f[tag==0],f[tag>0]))
group(ob,'03  |  颈顶接口',d['neck'])
for i,k in enumerate(['肩口与躯干','腰髋','手腕与掌指','大腿与足部'],1):
 ids=np.unique(f[tag==i]);group(ob,'1'+str(i)+'  |  '+k,ids[src[ids]<0])
def clone(sc,name):
 y=ob.copy();y.location.x=0;y.name=name;sc.collection.objects.link(y);return y
solo=clone(scene('V53.4  02   单体  /  可接头'),'03   颈口开放  ·  工作网格')
marked=clone(scene('V53.4  03   分区  /  青色为新增'),'04   补面分区  ·  共享工作网格')
marked.material_slots[1].material=teal
closed=clone(scene('V53.4  04   闭合检查  /  颈盖独立标记'),'05   颈口临时盖  ·  独立副本')
closed.data=mesh.copy();closed.data.name='闭合检查 · 额外 20 面'
import bmesh
m=closed.data;m.materials.append(tan)
bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();rim=[bm.verts[i] for i in d['neck']]
middle=bm.verts.new(tuple(np.mean(p[d['neck']],axis=0)*.001))
middle[bm.verts.layers.int['source_vertex']]=-1
for i,z in enumerate(rim):
 poly=bm.faces.new((rim[(i+1)%len(rim)],z,middle));poly.material_index=2
 poly[bm.faces.layers.int['patch_id']]=5;poly[bm.faces.layers.int['source_face']]=-1
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
bm.to_mesh(m);bm.free();m.update()
closed['状态']='仅用于闭合体检查。橙色面为临时封口。接头请用场景 02。'
note=B.texts.new('V53.4  |  使用说明')
note.write('V53.4     小刻 X1 原壳补全    /    F000 静态\n\n01    左侧为原始 X1，保留原始 UV 和 PMX 顶点组。右侧为补全结果。\n02    颈顶开口供接头，原点在中轴线上。\n03    青色是新增面，灰色是原面。01 右、02、03 共享同一网格。\n04    临时封颈的独立副本，橙色封盖仅用于闭合检查。\n\n在编辑模式可用顶点组区分原始点、新增点与交界。若要继续只改补面，请先选中原壳点并按 H 隐藏。\n原壳几何逐面校验，重合的 UV 拆点合为同一个几何点。source_vertex 保存其中一个原编号。原面 UV 逐角保留，新增面尚未展 UV。\n重建只针对缺失区域，完成版未绑定，未适配服装。\n')
C.view_layer.objects.active=ob
for area in C.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;rv=sp.region_3d
  sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=False
  sp.overlay.show_overlays=False;rv.view_rotation=Quaternion((1,0,0),math.pi/2)
  rv.view_location=(0,0,.726);rv.view_distance=2.68*sp.lens/72;rv.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
assert len(B.scenes)==4
copies=[]
for key in ['02   补全','03   颈口','04   补面','05   颈口']:
 o=next(o for o in B.objects if o.name.startswith(key));v,t=read(o)
 assert np.array_equal(v[t[:n0]],v0[t0])
 assert np.array_equal(v[:len(p)],(p*.001).astype('f')) and np.array_equal(t[:len(f)],f)
 vuv2=np.empty((len(t)*3,2),'f');o.data.uv_layers[0].data.foreach_get('uv',vuv2.ravel())
 assert np.array_equal(vuv2[:3*n0],d['uv'].astype('f'))
 ov=conflicts(v,t);assert not ov
 copies.append(dict(name=o.name,points=len(v),faces=len(t),source_face_corners_equal=True,corner_displacement_mm=0,source_uv_equal=True,nonadjacent_pairs=ov))
audit=dict(file=str(file.name),source=str(raw.name),source_vertices=len(v0),source_faces=n0,source_corner_tests=n0*3,blender=bpy.app.version_string,scenes=sorted(s.name for s in B.scenes),objects=copies)
(D/'Audit/blender.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf8')
print('PASS',file,'maximum original offset = 0 mm',len(copies))
