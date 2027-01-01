"""Session-only viewing tools for the V53.3 study. No file writes or preference changes."""
import bpy,math
from mathutils import Quaternion
from bpy.props import StringProperty
def scenes():
 return {s.get('trial'):s for s in bpy.data.scenes if s.get('trial') in ('S0','S1')}
def frame(area,z=.875,height=1.94,angle=0):
 sp=area.spaces.active;v=sp.region_3d
 r=next((r for r in area.regions if r.type=='WINDOW'),None)
 ratio=(r.width/max(r.height,1) if r and r.width>4 and r.height>4 else 1.65)
 v.view_perspective='ORTHO';v.view_rotation=Quaternion((0,0,1),math.radians(angle))@Quaternion((1,0,0),math.pi/2)
 v.view_location=(0,0,z);v.view_distance=height*max(1,ratio)*sp.lens/72
 sp.overlay.show_overlays=False
def outline(scene):
 return next((o for o in scene.objects if o.type=='MESH' and o.name.endswith(' / 0012')),None)
# View-layer isolation only. Switching comparisons restores the previous scene before applying the filter.
preset='full'
saved={}
subsets={'white':{'Dress','白裙折边'},'stack':{'Dress','白裙折边','Cascade','Middle','Turn','0940','0937','0943'},'skin':{'0972','0973'},'sleeves':{'0938','0939','0940','0937','0943','0941','0942','0974','0935','0936'}}
def isolate_layer(sc,which):
 global preset
 preset=which
 # Each scene is restored from its own snapshot. Render visibility stays unchanged.
 k=sc.get('trial')
 mesh=[o for o in bpy.context.view_layer.objects if o.type=='MESH']
 if k not in saved:
  if which=='full':return
  saved[k]={o.name:o.hide_get() for o in mesh}
 for o in mesh:
  n=o.name.split(' / ')[-1]
  before=saved[k].get(o.name,False)
  state=before if which=='full' else n not in subsets[which]
  if o.hide_get()!=state:o.hide_set(state)
 if which=='full':saved.pop(k,None)
 bpy.context.view_layer.update()
def sync_face():
 c=bpy.context
 if not c.window or not c.screen or c.scene.get('trial') not in ('S0','S1'):return None
 ar=[a for a in c.screen.areas if a.type=='VIEW_3D']
 if not ar:return .35
 o=outline(c.scene)
 if o:
  # Only the outline shell is hidden in workbench. Leave render visibility untouched.
  hide=preset!='full' or all(a.spaces.active.shading.type in ('SOLID','WIREFRAME') for a in ar)
  if o.hide_get()!=hide:o.hide_set(hide)
 return .25
class KS533_OT_show(bpy.types.Operator):
 bl_idname='ks533.show'
 bl_label='基石少女 · 比较'
 bl_description='在当前窗口切换视图，不改网格或关键帧'
 action:StringProperty()
 def execute(self,c):
  a=self.action;pool=scenes();sc=c.scene;ar=c.area;sp=ar.spaces.active
  if sc not in pool.values():return {'CANCELLED'}
  if a in pool:
   f=sc.frame_current;mode=preset
   isolate_layer(sc,'full')
   c.window.scene=pool[a];pool[a].frame_set(min(f,pool[a].frame_end))
   isolate_layer(pool[a],mode)
  elif a in (*subsets,'full'):
   isolate_layer(sc,a)
   if a=='skin':frame(ar,1.30,.54,0);sp.shading.type='SOLID';sp.shading.color_type='SINGLE';sp.shading.single_color=(.69,.74,.82)
   elif a in ('white','stack'):frame(ar,1.10,.79)
   elif a=='sleeves':frame(ar,1.24,1.12)
   else:frame(ar)
  elif a.startswith('f') and a[1:].isdigit():sc.frame_set(int(a[1:]))
  elif a.startswith('v'):
   sp.region_3d.view_rotation=Quaternion((0,0,1),math.radians(int(a[1:])))@Quaternion((1,0,0),math.pi/2)
   sp.region_3d.view_perspective='ORTHO'
  elif a=='all':frame(ar)
  elif a=='hem':frame(ar,.92,.61)
  elif a=='bust':frame(ar,1.28,1.01)
  elif a=='neck':frame(ar,1.403,.445)
  elif a in ('wristL','wristR'):
   end=' / '+('0942' if a.endswith('R') else '0941')
   o=next(o for o in sc.objects if o.name.endswith(end))
   g=o.evaluated_get(c.evaluated_depsgraph_get())
   from mathutils import Vector
   mid=g.matrix_world@(sum((Vector(t) for t in g.bound_box),Vector())*.125)
   frame(ar,mid.z,.32, -55 if a.endswith('R') else 55)
   sp.region_3d.view_location=mid
  elif a in ('acromion','palms','fore','knees','calves','lumbar','ribcage'):
   sc.frame_set(0);isolate_layer(sc,'skin')
   x,y,z,h,ang={'acromion':(0,0,1.327,.342,0),'palms':(.439,0,.955,.22,52),'fore':(.29,0,1.135,.36,180),'knees':(0,0,.561,.326,0),'calves':(0,0,.394,.53,180),'lumbar':(0,0,1.196,.49,180),'ribcage':(0,0,1.196,.49,0)}[a]
   frame(ar,z,h,ang);sp.region_3d.view_location=(x,y,z);sp.shading.type='SOLID';sp.shading.color_type='SINGLE';sp.shading.single_color=(.69,.74,.82)
  elif a=='wire':
   sp.overlay.show_wireframes=not(sp.overlay.show_wireframes and sp.overlay.show_overlays)
   sp.overlay.show_overlays=sp.overlay.show_wireframes
   sp.overlay.show_bones=False;sp.overlay.show_extras=False;sp.overlay.show_floor=False
  elif a=='clay':
   sp.shading.type='SOLID';sp.shading.color_type='SINGLE';sp.shading.single_color=(.7,.76,.84);sp.overlay.show_overlays=False
  elif a=='face':frame(ar,1.51,.42)
  elif a=='under':frame(ar,1.22,.68)
  elif a=='mat':sp.shading.type='MATERIAL';sp.overlay.show_overlays=False
  sync_face()
  return {'FINISHED'}
def item(row,cap,a,dep=False):
 row.operator('ks533.show',text=cap,depress=dep).action=a
def menu(self,c):
 s=c.scene
 if s.get('trial') not in scenes() or not scenes():return
 r=self.layout.row(align=True)
 for k in sorted(scenes()):item(r,k,k,s.get('trial')==k)
 r.separator()
 for cap,a in [('整装','full'),('白裙','white'),('叠穿','stack'),('人体','skin'),('衣袖','sleeves')]:item(r,cap,a,preset==a)
 r.separator()
 for cap,a in [('肩峰','acromion'),('胸腹','ribcage'),('腰背','lumbar'),('前臂','fore'),('手指','palms'),('膝','knees'),('小腿','calves')]:item(r,cap,a)
 r.separator()
 for cap,a in [('全身','all'),('肩袖','bust'),('领口','neck'),('裙褶','hem'),('右袖饰','wristR'),('左袖饰','wristL'),('腋下','under'),('脸部','face'),('正','v0'),('斜','v45'),('侧','v90'),('背','v180')]:item(r,cap,a)
 r.separator()
 for f,cap in [(171,'垂臂'),(37,'过顶'),(85,'招手'),(120,'屈肘'),(130,'交臂')]:
  if f<=s.frame_end:item(r,cap,'f'+str(f),s.frame_current==f)
 r.separator()
 for cap,a in [('灰模','clay'),('材质','mat'),('线框','wire')]:item(r,cap,a)
 r.separator()
def init():
 c=bpy.context;pool=scenes()
 if len(pool)!=2:return
 c.window.scene=pool['S1'];c.scene.frame_set(171)
 for a in c.screen.areas:
  if a.type=='VIEW_3D':
   frame(a);a.spaces.active.shading.type='MATERIAL';a.tag_redraw()
 sync_face()
 print('V53.3 READY',c.scene.name,c.scene.frame_current,flush=True)
if len(scenes())==2:
 bpy.utils.register_class(KS533_OT_show);bpy.types.VIEW3D_HT_header.prepend(menu)
 if bpy.app.background:
  init();a=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D')
  with bpy.context.temp_override(area=a):
   for act in ['S0','f171','white','stack','S1','white','skin','f130','S0','sleeves','full','S1','f171','clay','mat','S1','wristR','wristL','neck','under','clay','mat','S1','f120','clay','mat','S1','f173','bust','v90','clay','wire','wire','face','mat','all']:
    assert bpy.ops.ks533.show(action=act)=={'FINISHED'}
    if preset in subsets:
     visible={o.name.split(' / ')[-1] for o in bpy.context.view_layer.objects if o.type=='MESH' and not o.hide_get()}
     assert visible==subsets[preset],(preset,visible)
    if act in ('clay','mat'):assert outline(bpy.context.scene).hide_get()==(act=='clay')
  assert bpy.context.scene.get('trial')=='S1' and bpy.context.scene.frame_current==173
  print('V53.3 Toolbar verified',flush=True)
 else:
  bpy.app.timers.register(init,first_interval=.6)
  bpy.app.timers.register(sync_face,first_interval=1.25)
