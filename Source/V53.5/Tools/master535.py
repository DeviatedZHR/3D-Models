import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build535 import *
def frame(sc):
 for a in C.screen.areas:
  if a.type!='VIEW_3D':continue
  sp=a.spaces.active;sp.shading.type='MATERIAL';sp.overlay.show_overlays=False;sp.show_region_ui=False
  sp.clip_start=.005;rv=sp.region_3d;rv.view_perspective='ORTHO'
  rv.view_rotation=Quaternion((1,0,0),pi/2);rv.view_location=(0,0,.88)
  rv.view_distance=max(1.68,1.97*a.width/max(1,a.height))*sp.lens/72
def annotate(sc):
 sc.frame_start=0;sc.frame_end=171;sc.use_preview_range=False
 sc.timeline_markers.clear()
 for t,n in [(0,'A 字'),(13,'平举'),(37,'上举'),(85,'挥手'),(130,'交臂'),(140,'迈步'),(150,'屈膝'),(160,'坐姿'),(171,'自然垂臂')]:sc.timeline_markers.new(n,frame=t)
if __name__=='__main__':
 sc,s1,obs=start()
 base=B.scenes.new('03  V53.4  ·  小刻补全原壳');base['trial']='X1';base.world=sc.world
 raw=fill(base.collection,'X1 / V53.4 / 12003',k.q,k.T);gray=mat('535 · 冷灰',(.57,.61,.675))
 raw.data.materials.append(gray)
 for o in sc.objects:
  if o.type in ['LIGHT','CAMERA']:base.collection.objects.link(o)
 base.camera=sc.camera
 inspect=B.scenes.new('04  V53.5  ·  灰模与安全裤');inspect['trial']='G1';inspect.world=sc.world
 inspect.collection.objects.link(rigof(sc))
 for o in sc.objects:
  if o.type in ['LIGHT','CAMERA']:inspect.collection.objects.link(o)
 inspect.camera=sc.camera
 for n in (k.head+' 0972 0973').split():
  if n not in obs:continue
  a=obs[n].copy();a.name='灰模 / '+n;inspect.collection.objects.link(a)
  for sl in a.material_slots:
   sl.link='OBJECT';sl.material=gray
  if n=='0973':a.material_slots[0].material=mat('535 · 裤片',(.262,.32,.405))
 foot=obs['0972'];g=group(foot,'V53.5 · 鞋外皮肤',np.flatnonzero(k.body()[:,2]>105))
 mask=foot.modifiers.new('V53.5 · 鞋内隐藏 / 可逆','MASK');mask.vertex_group=g.name
 annotate(sc);annotate(inspect)
 bpy.data.texts.new('00  阅读  ·  V53.5').write("""基石少女 / V53.5   ·   T1 适衣审阅
01   直接使用补全人体。0972 大腿与颈部改动有顶点组。鞋内隐藏可在修改器中关闭。
02   S1 原版对照。03   V53.4 原壳静态。04   T1 灰模，保留完整双足，身体共用网格与骨架。
场景切换后请对齐帧号。0 为 A 字，171 为垂臂，1–170 为动作测试，镜头不随动作改变。
服装形态键控制静态适配。几何节点根据实时接触更新局部余量。0973 是小刻短裤主片改制的安全裤。
本轮只核对几何与绑定，UV 岛与通道贴图未进入 V54。请在材质预览或渲染模式检查眼睛。""")
 activate(s1,171);activate(inspect,0);activate(sc,171)
 bpy.ops.object.select_all(action='DESELECT');C.view_layer.objects.active=foot
 for o in sc.objects:
  if o.type=='MESH' and o.hide_render:o.hide_set(True)
 frame(sc)
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
 print('images',[(i.name,i.filepath[:25])for i in B.images if i.source=='FILE'and not i.packed_file][:5])
 print('scenes',[(s.name,len(s.objects))for s in B.scenes])
 bpy.ops.wm.save_as_mainfile(filepath=str(target535),compress=True,relative_remap=False)
 print('saved',target535,flush=True)
