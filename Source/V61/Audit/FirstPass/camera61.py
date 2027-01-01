"""Linked portrait and full-body cameras, track the face with a small amount of lag."""
def choreography61(q,response):
 from mathutils import Vector
 def soften(a):return a*a*a*(10.+a*(6.*a-15.))
 def clean(p,sigma):
  d=int(math.ceil(3*sigma));z=np.exp(-.5*(np.arange(-d,d+1)/sigma)**2)
  return np.array([np.convolve(np.pad(c,(d,d),mode='edge'),z/z.sum(),'valid') for c in np.array(p).T]).T
 n=q['count'];head=clean(response['focus'],3.8);root=clean(response['root'],6.7)
 paths={'face':[],'full':[]}
 for i in range(n):
  def rise(a,b):return soften(max(0,min(1,(i-a)/(b-a))))
  a=rise(0,n-1)
  directing=rise(59,123)-rise(182,247)
  connect=rise(212,322)
  for v in paths:
   if v=='full':
    target=(.016+.089*directing+.23*root[i,0],.0,.844+.005*directing)
    eye=(-.38+.77*a,-5.46,1.125+.098*a)
    span=1.913+.09*directing-.019*connect
   else:
    target=head[i]+np.array([-.01+.04*directing+.009*connect,0,-.051-.021*directing+.008*connect])
    eye=(-.53+1.16*a+.46*directing,-4.18,1.535+.035*directing)
    span=.536+.075*directing-.058*connect
   t=Vector(target);w=Vector(eye);rot=(t-w).to_track_quat('-Z','Y')
   paths[v].append((list(w),list(rot),36.*(t-w).length/span))
 return paths
def camera61(q,response):
 cams={};paths=choreography61(q,response)
 for view,label in [('face','近景'),('full','全身')]:
  name='W1 · 引路 / '+label
  o=bpy.data.objects.new(name,bpy.data.cameras.new(name));s.collection.objects.link(o)
  o.data.type='PERSP';o.data.sensor_fit='VERTICAL';o.data.sensor_height=36.;o.data.display_size=.12
  o.rotation_mode='QUATERNION';o.data.dof.use_dof=False
  shots=paths[view]
  strip_action(o,name+' / 跟随',dict(location=[t[0] for t in shots],rotation_quaternion=[t[1] for t in shots]),first)
  strip_action(o.data,name+' / 取景',dict(lens=[[t[2]]for t in shots]),first)
  cams[view]=o.name
 s.camera=o
 s.render.resolution_x=720;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.fps=24;s.render.fps_base=1.
 s.render.filepath='//../Temp/W1_'
 s.frame_end=max(s.frame_end,first+q['count']-1)
 s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=first+q['count']-1
 mark=s.timeline_markers.new('相机 / 引路',frame=first);mark.camera=o
 for key,label in [('notice','察觉'),('turn','转向'),('open','引路'),('confirm','确认'),('nod','点头'),('relax','放松')]:
  if key in q['events']:s.timeline_markers.new('W1 · '+label,frame=first+q['events'][key])
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.camera=o
   rv=v.region_3d;rv.view_location=(0,0,.88);rv.view_distance=4.2;rv.view_perspective='CAMERA';rv.view_camera_zoom=3.;rv.view_camera_offset=(0.,0.)
 return cams,paths
