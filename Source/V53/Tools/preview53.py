"""Session-only viewing tools for the V53 study. No file writes or preference changes."""
import bpy,math
from mathutils import Quaternion
from bpy.props import StringProperty
def scenes():
 return {s.get('trial'):s for s in bpy.data.scenes if s.get('trial') in ('P0','P1','P2','P3')}
def frame(area,z=.875,height=1.94,angle=0):
 sp=area.spaces.active;v=sp.region_3d
 r=next((r for r in area.regions if r.type=='WINDOW'),None)
 ratio=(r.width/max(r.height,1) if r and r.width>4 and r.height>4 else 1.65)
 v.view_perspective='ORTHO';v.view_rotation=Quaternion((0,0,1),math.radians(angle))@Quaternion((1,0,0),math.pi/2)
 v.view_location=(0,0,z);v.view_distance=height*max(1,ratio)*sp.lens/72
 sp.overlay.show_overlays=False
def outline(scene):
 return next((o for o in scene.objects if o.type=='MESH' and o.name.endswith(' / 0012')),None)
def sync_face():
 c=bpy.context
 if not c.window or not c.screen or c.scene.get('trial') not in ('P0','P1','P2','P3'):return None
 ar=[a for a in c.screen.areas if a.type=='VIEW_3D']
 if not ar:return .35
 o=outline(c.scene)
 if o:
  # Only the outline shell is hidden in workbench. Leave render visibility untouched.
  hide=all(a.spaces.active.shading.type in ('SOLID','WIREFRAME') for a in ar)
  if o.hide_get()!=hide:o.hide_set(hide)
 return .25
class KS53_OT_show(bpy.types.Operator):
 bl_idname='ks53.show'
 bl_label='基石少女 · 比较'
 bl_description='在当前窗口切换视图，不改网格或关键帧'
 action:StringProperty()
 def execute(self,c):
  a=self.action;pool=scenes();sc=c.scene;ar=c.area;sp=ar.spaces.active
  if sc not in pool.values():return {'CANCELLED'}
  if a in pool:
   f=sc.frame_current;c.window.scene=pool[a];pool[a].frame_set(min(f,pool[a].frame_end))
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
 row.operator('ks53.show',text=cap,depress=dep).action=a
def menu(self,c):
 s=c.scene
 if s.get('trial') not in scenes() or not scenes():return
 r=self.layout.row(align=True)
 for k in sorted(scenes()):item(r,k,k,s.get('trial')==k)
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
 if len(pool)!=4:return
 c.window.scene=pool['P3'];c.scene.frame_set(171)
 for a in c.screen.areas:
  if a.type=='VIEW_3D':
   frame(a);a.spaces.active.shading.type='MATERIAL';a.tag_redraw()
 sync_face()
 print('V53 READY',c.scene.name,c.scene.frame_current,flush=True)
if len(scenes())==4:
 bpy.utils.register_class(KS53_OT_show);bpy.types.VIEW3D_HT_header.prepend(menu)
 if bpy.app.background:
  init();a=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D')
  with bpy.context.temp_override(area=a):
   for act in ['P0','f171','clay','mat','P1','wristR','wristL','neck','under','clay','mat','P3','f120','clay','mat','P2','f173','bust','v90','clay','wire','wire','face','mat','all']:
    assert bpy.ops.ks53.show(action=act)=={'FINISHED'}
    if act in ('clay','mat'):assert outline(bpy.context.scene).hide_get()==(act=='clay')
  assert bpy.context.scene.get('trial')=='P2' and bpy.context.scene.frame_current==173
  print('V53 Toolbar verified',flush=True)
 else:
  bpy.app.timers.register(init,first_interval=.6)
  bpy.app.timers.register(sync_face,first_interval=1.25)
