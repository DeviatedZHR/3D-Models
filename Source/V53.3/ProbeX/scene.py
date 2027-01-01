import bpy,numpy as np,math,json
from pathlib import Path
from mathutils import Quaternion
R=Path(__file__).resolve().parent;V=R.parent
src=np.load(R/'raw.npz');a=np.load(R/'fit.npz');s=np.load(V/'Temp/S1.npz')
target=R/'基石少女-小刻网格试套.blend';assert not target.exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
C=bpy.context;B=bpy.data;sc=C.scene;sc.name='S1　X1　X2　X3  |  静态试套';sc.frame_start=0;sc.frame_end=0;sc.frame_set(0)
def collection(name):
 c=B.collections.new(name);sc.collection.children.link(c);return c
g1=collection('01　皮肤对比 · 左至右');g2=collection('02　试穿 · 开启眼睛查看');g3=collection('03　头发与面部 · 保持 S1')
def make(c,name,v,f,offset,color=(.69,.75,.83,1)):
 m=B.meshes.new(name);m.from_pydata((v*.001).tolist(),[],f.tolist());m.update()
 assert len(m.polygons)==len(f)
 for t in m.polygons:t.use_smooth=True
 o=B.objects.new(name,m);c.objects.link(o);o.location.x=offset;o.color=color;return o
def key(o,name,v):
 o.shape_key_add(name='Basis',from_mix=False);key=o.shape_key_add(name=name,from_mix=False)
 key.data.foreach_set('co',(v*.001).astype('f').ravel());key.value=1.
def tag(o,ids):
 att=o.data.attributes.new('source_vertex','INT','POINT');att.data.foreach_set('value',ids.astype('i'))
def garment(part,name,c,col):
 lab=s['ids'][s['part']];f=s['f'];f=f[np.isin(lab[f[:,0]],part)]
 sel,iv=np.unique(f.ravel(),return_inverse=True)
 o=make(c,'S1 · '+name,s['v'][0,sel],iv.reshape(-1,3),-1.56,col)
 for k,x in zip(['X1','X2','X3'],[-.52,.52,1.56]):
  ob=o.copy();ob.location.x=x;ob.name=k+' · '+name;c.objects.link(ob)
q=src['q'];f=src['G'];adj=np.load(R/'X2.npy')
u,inv=np.unique(f.ravel(),return_inverse=True);t=inv.reshape(-1,3)
o=make(g1,'S1 · 原人体',a['v'],a['f'],-1.56);tag(o,np.arange(len(a['v'])))
for k,x in [('X1',-.52),('X2',.52)]:
 ob=make(g1,k+(' · 对齐原皮肤'if k=='X1'else' · 原拓扑适衣'),q[u],t,x);tag(ob,u)
 ob['来源']='用户参考 小刻 / 9 肌 / Z≤1430 / F000';ob['源指纹']=str(src['rawsha'])
 m=ob.data;uv=m.uv_layers.new(name='PMX_skin');uv.data.foreach_set('uv',src['uv'][f.ravel()].astype('f').ravel())
 lut={};weights=src['ws'][u];ids=src['bones'][u]
 for i,(w,b)in enumerate(zip(weights,ids)):
  for z,j in zip(w,b):
   if z<.00001:continue
   if j not in lut:lut[j]=ob.vertex_groups.new(name=str(src['names'][j]))
   lut[j].add([i],float(z),'REPLACE')
 if k=='X2':key(ob,'适应 S1 衣层',adj[u])
o=make(g1,'X3 · 连续人体',a['v'],a['f'],1.56);tag(o,np.arange(len(a['v'])));key(o,'局部投射与缺面过渡',a['new'])
garment(['Dress'],'白裙',g2,(.9,.89,.94,1))
garment(['0937','0938','0939','0940','0943','0941','0942','0974'],'外衣',g2,(.048,.088,.26,1))
garment(['0010','0538','0539','0422','0423'],'头部',g3,(.70,.73,.78,1))
for group in [g2,g3]:C.view_layer.layer_collection.children[group.name].hide_viewport=True
for area in C.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;rv=sp.region_3d
  sp.shading.type='SOLID';sp.shading.color_type='OBJECT';sp.overlay.show_overlays=False;rv.view_rotation=Quaternion((1,0,0),math.pi/2)
  rv.view_location=(0,0,.91);rv.view_distance=4.45*sp.lens/72;rv.view_perspective='ORTHO'
b=B.texts.new('00 · 试套说明')
b.write('左起依次是 S1 原人体、X1 按肩肘与指段对齐的小刻身体皮肤、X2 保留 X1 面序的适衣版本、X3 保留 S1 连续拓扑的轮廓投射版本。\n在大纲中点开 02 和 03 的眼睛可以叠加同一套衣物、头部。X2 与 X3 的形态键可拖动，数值 0 分别对应 X1 与 S1。\nX1/X2 保留参考皮肤 UV、顶点源编号和 PMX 原始顶点组。X3 仅在左腿存在皮肤的区段借用了镜像作为右腿参考。F000 仅静态几何研究，无骨架驱动、无动态验收。')
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(target))
for name,f0,v0 in [('X1',t,q[u]),('X2',t,adj[u]),('S1',a['f'],a['v']),('X3',a['f'],a['new'])]:
 ob=next(o for o in C.scene.collection.children[0].objects if o.name.startswith(name));m=ob.evaluated_get(C.evaluated_depsgraph_get()).data
 v=np.empty(v0.shape,'f');m.vertices.foreach_get('co',v.ravel());ff=np.empty(f0.shape,'i');m.loops.foreach_get('vertex_index',ff.ravel())
 assert np.array_equal(f0,ff) and abs(v*1000-v0).max()<.001
 print(name,len(m.vertices),len(m.polygons),abs(v*1000-v0).max())
