"""Session-only viewing tools for the V52.14 study. No file writes or preference changes."""
import bpy,math
from mathutils import Quaternion
from bpy.props import StringProperty
def scenes():
 return {s.get('trial'):s for s in bpy.data.scenes if s.get('trial') in ('A0','A1','A2','A3')}
def frame(area,z=.875,height=1.94,angle=0):
 sp=area.spaces.active;v=sp.region_3d
 r=next((r for r in area.regions if r.type=='WINDOW'),None)
 ratio=(r.width/max(r.height,1) if r and r.width>4 and r.height>4 else 1.65)
 v.view_perspective='ORTHO';v.view_rotation=Quaternion((0,0,1),math.radians(angle))@Quaternion((1,0,0),math.pi/2)
 v.view_location=(0,0,z);v.view_distance=height*max(1,ratio)*sp.lens/72
 sp.overlay.show_overlays=False
class KS14_OT_show(bpy.types.Operator):
 bl_idname='ks14.show'
 bl_label='基石少女 · 比较'
 bl_description='在当前窗口切换视图，不改网格或关键帧'
 action:StringProperty()
 def execute(self,c):
  a=self.action;pool=scenes();sc=c.scene;ar=c.area;sp=ar.spaces.active
  if sc not in pool.values():return {'CANCELLED'}
  if a in pool:
   f=sc.frame_current;c.window.scene=pool[a];pool[a].frame_set(min(f,pool[a].frame_end))
  elif a.startswith('f'):sc.frame_set(int(a[1:]))
  elif a.startswith('v'):
   sp.region_3d.view_rotation=Quaternion((0,0,1),math.radians(int(a[1:])))@Quaternion((1,0,0),math.pi/2)
   sp.region_3d.view_perspective='ORTHO'
  elif a=='all':frame(ar)
  elif a=='bust':frame(ar,1.28,1.01)
  elif a=='wire':
   sp.overlay.show_wireframes=not(sp.overlay.show_wireframes and sp.overlay.show_overlays)
   sp.overlay.show_overlays=sp.overlay.show_wireframes
   sp.overlay.show_bones=False;sp.overlay.show_extras=False;sp.overlay.show_floor=False
  elif a=='clay':
   sp.shading.type='SOLID';sp.shading.color_type='SINGLE';sp.shading.single_color=(.7,.76,.84);sp.overlay.show_overlays=False
  elif a=='tex':
   sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.overlay.show_overlays=False
  elif a=='mat':sp.shading.type='MATERIAL';sp.overlay.show_overlays=False
  return {'FINISHED'}
def item(row,cap,a,dep=False):
 row.operator('ks14.show',text=cap,depress=dep).action=a
def menu(self,c):
 s=c.scene
 if s.get('trial') not in scenes() or not scenes():return
 r=self.layout.row(align=True)
 for k in sorted(scenes()):item(r,k,k,s.get('trial')==k)
 r.separator()
 for cap,a in [('全身','all'),('肩袖','bust'),('正','v0'),('斜','v45'),('侧','v90'),('背','v180')]:item(r,cap,a)
 r.separator()
 for f,cap in [(171,'垂臂'),(172,'H1'),(173,'H2'),(174,'H3')]:
  if f<=s.frame_end:item(r,cap,'f'+str(f),s.frame_current==f)
 r.separator()
 for cap,a in [('灰模','clay'),('贴图','tex'),('材质','mat'),('线框','wire')]:item(r,cap,a)
 r.separator()
def init():
 c=bpy.context;pool=scenes()
 if len(pool)!=4:return
 c.window.scene=pool['A2'];c.scene.frame_set(171)
 for a in c.screen.areas:
  if a.type=='VIEW_3D':
   frame(a);a.tag_redraw()
 print('V52.14 READY',c.scene.name,c.scene.frame_current,flush=True)
if len(scenes())==4:
 bpy.utils.register_class(KS14_OT_show);bpy.types.VIEW3D_HT_header.prepend(menu)
 if bpy.app.background:
  init();a=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D')
  with bpy.context.temp_override(area=a):
   for act in ['A3','f120','A2','f173','bust','v90','clay','wire','wire','tex','all']:
    assert bpy.ops.ks14.show(action=act)=={'FINISHED'}
  assert bpy.context.scene.get('trial')=='A2' and bpy.context.scene.frame_current==173
  print('V52.14 Toolbar verified',flush=True)
 else:bpy.app.timers.register(init,first_interval=.6)

