# H2 is the only input. Keep A1 and all facial vertices unchanged.
def find(items,start):return next(n for n in items if n.name.startswith(start))
def label(nt,title):return next(n for n in nt.nodes if n.label==title)
def group(nt,start):return next(n for n in nt.nodes if n.type=='GROUP' and n.node_tree.name.startswith(start))
def mat(k,j):return obj(k).data.materials[j]
def tree(k,j):return mat(k,j).node_tree
def node(t,typ,title,x,y):
 n=t.nodes.new('ShaderNode'+typ);n.label=title;n.location=(x,y);n.width=177;return n
def seti(n,i,v):
 if isinstance(v,bpy.types.NodeSocket):n.id_data.links.new(v,n.inputs[i])
 else:
  assert not n.inputs[i].is_linked,(n.label,i)
  n.inputs[i].default_value=v
def arithmetic(t,op,title,a,b,x,y):
 n=node(t,'Math',title,x,y);n.operation=op;seti(n,0,a);seti(n,1,b);return n.outputs[0]
def c3(a,b,c):return (a,b,c,1)
exec((base/'Tools/curl.py').read_text('utf8'))
exec((base/'Tools/details.py').read_text('utf8'))
exec((base/'Tools/strand.py').read_text('utf8'))
exec((base/'Tools/sidelocks.py').read_text('utf8'))

# A local portrait camera for F12. H2's cameras, body and actions stay intact.
lens=bpy.data.cameras.new('551 · 近景')
portrait_cam=bpy.data.objects.new('551 · 近景',lens);s.collection.objects.link(portrait_cam)
lens.type='ORTHO';lens.ortho_scale=.468;lens.sensor_fit='AUTO'
R=Euler((radians(87),0,radians(-13)),'XYZ').to_matrix()
M=R.to_4x4();M.translation=Vector((0,-.014,1.49))+R@Vector((0,0,2.8))
portrait_cam.matrix_world=M;s.camera=portrait_cam
s.render.resolution_x=1120;s.render.resolution_y=1400;s.render.resolution_percentage=100
s.render.use_compositing=False;s.render.use_sequencer=False;s.render.use_border=False;s.render.film_transparent=False
s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.cycles.samples=24;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=6;s.cycles.diffuse_bounces=1;s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=False;s.cycles.seed=41
s['V551_笑眼']={'Blink':1.,'Smile':.56,'Joy':.114,'HappyLid':.455,'LidArc':0.}
s['V551_半闭']={'Blink':.50,'Smile':.05,'Joy':.0,'HappyLid':.25,'LidArc':1.}
s['V551_生效对象']='0010, 0012, 0422, 0423 上同名形态键。头发 0538 的最后一个形态键与独立侧发 F1.SideLocks 配合使用。'
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
  rv=sp.region_3d;rv.view_location=(0,-.01,1.434);rv.view_distance=.585;rv.view_perspective='ORTHO';rv.view_rotation=R.to_quaternion()
s.frame_set(171);update()
