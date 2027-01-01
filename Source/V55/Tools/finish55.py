# Executed in the isolated B1 copy in shoot55.py. No external data is linked.
# Independently adapt the archived V34 silver and V37 light/iris graphs to the two-scene B1 rig.
def find(items,start):return next(n for n in items if n.name.startswith(start))
def label(nt,title):return next(n for n in nt.nodes if n.label==title)
def group(nt,start):return next(n for n in nt.nodes if n.type=='GROUP' and n.node_tree.name.startswith(start))
def mat(k,j):return obj(k).data.materials[j]
def tree(k,j):return mat(k,j).node_tree
def clone(t,title):
 x=t.copy();x.name='55 · '+title;x.animation_data_clear();return x
def point(nt,pre,q):
 for n in nt.nodes:
  if n.type=='GROUP' and n.node_tree.name.startswith(pre):n.node_tree=q
def drv(socket,variables,expr):
 d=socket.driver_add('default_value').driver
 d.type='SCRIPTED'
 for key,source,path in variables:
  v=d.variables.new();v.type='SINGLE_PROP';v.name=key
  if isinstance(source,bpy.types.Key):v.targets[0].id_type='KEY'
  v.targets[0].id=source;v.targets[0].data_path=path
 d.expression=expr;assert d.is_simple_expression
def axis(o,i,j):return (o,'matrix_world[%d][%d]'%(i,j))
def restore():
 lamp=find(s.objects,'主光 · 天光'); h=find(s.objects,'37 · 头部光照基准')
 print('basis',h.matrix_world,'sun',lamp.matrix_world,flush=True)
 protected=set(m for a in bpy.data.scenes if a!=s for o in a.objects if o.type=='MESH' for m in o.data.materials)
 assert not protected.intersection({m for id in ['0538','0539','0010','0422','0423'] for m in obj(id).data.materials})
 strand=clone(group(tree('0538',0),'34 · 银发｜').node_tree,'银白发束 · 双层丝光')
 light=clone(group(strand,'34 · 光照方向').node_tree,'发丝主光')
 head=clone(group(tree('0010',0),'37 · 头部光向').node_tree,'头部光向')
 cheek=clone(group(tree('0010',0),'37 · 颊面').node_tree,'面部光影')
 iris=clone(group(tree('0010',1),'37 · 琉璃').node_tree,'虹膜 · 视线与睑影')
 for nt in [tree('0538',0),tree('0538',1),tree('0539',0)]:point(nt,'34 · 银发｜',strand)
 point(strand,'34 · 光照方向',light)
 for nt in [tree('0010',0),iris,cheek]:point(nt,'37 · 头部光向',head)
 point(tree('0010',0),'37 · 颊面',cheek);point(tree('0010',1),'37 · 琉璃',iris)
 label(head,'固定在 A 姿的归一坐标').object=h
 # Set a backlight based on the actual rim SUN, independent of the archived studio controller.
 rim=find(s.objects,'轮廓光 · 星蓝')
 drv(label(light,'StudioBacklight').outputs[0],[('watts',rim,'data.energy')],'min(1,max(0,watts/2.7))')
 for i,k in enumerate('XYZ'):
  sun=('p',*axis(lamp,2,i))
  drv(label(light,'主光 · 与天光控制器联动').inputs[i],[sun],'p')
  drv(label(head,'主光真实方向').inputs[i],[sun],'p')
  for j in range(3):drv(label(head,'头部 '+k+' 轴').inputs[j],[('p',*axis(h,i,j))],'p')
  axes=[(a,*axis(h,i,j))for j,a in enumerate('uvw')]+[(a,*axis(lamp,2,j)) for j,a in enumerate('xyz')]
  drv(label(head,'主光 × 头部逆旋转').inputs[i],axes,'(u*x+v*y+w*z)/sqrt(max(1e-12,(u*u+v*v+w*w)*(x*x+y*y+z*z)))')
 keys=obj('0010').data.shape_keys
 for name,ctrl,expr in [('blink',['Blink'],'a'),('gazeX',['LookRight','LookLeft'],'a-b'),('gazeY',['LookUp','LookDown'],'a-b')]:
  drv(label(iris,name).outputs[0],[(v,keys,'key_blocks["'+ctrlname+'"].value') for v,ctrlname in zip('ab',ctrl)],expr)
 return strand,light,head,cheek,iris
strand,light,head,cheek,iris=restore()
s.frame_set(171);update()
print('check live',[[i.default_value for i in label(t,l).inputs] for t,l in [(light,'主光 · 与天光控制器联动'),(head,'主光 × 头部逆旋转'),(head,'头部 Y 轴')]],flush=True)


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
def fit(st):
 # Rotate source tangent in head space. V32.Tangent stores rest coordinates.
 # Reuse the 3 physical axes with V37 head tracking in the local hair group.
 g=st
 tangent=label(g,'发流方向')
 raw=label(g,'发流 · 物体至世界').inputs[0].links[0].from_socket
 xyz=node(g,'SeparateXYZ','静置发流',-1320,-2100);seti(xyz,0,raw)
 parts=[]
 for j,k in enumerate('XYZ'):
  m=node(g,'CombineXYZ','发向 · 头部 '+k,-1330,-2410-j*255)
  for u in range(3):drv(m.inputs[u],[('p',*axis(find(s.objects,'37 · 头部光照基准'),j,u))],'p')
  sc=node(g,'VectorMath','转头 · '+k,-1090,-2220-j*270);sc.operation='SCALE'
  seti(sc,0,m.outputs[0]);seti(sc,3,xyz.outputs[j]);parts.append(sc.outputs[0])
 a=node(g,'VectorMath','发流 XY',-859,-2390);a.operation='ADD';seti(a,0,parts[0]);seti(a,1,parts[1])
 b=node(g,'VectorMath','发流 XYZ',-640,-2440);b.operation='ADD';seti(b,0,a.outputs[0]);seti(b,1,parts[2])
 seti(tangent,0,b.outputs[0])
 # lilToon / lil_common_frag.hlsl: separate lobe offsets, sharpness and intensity.
 # Keep the archived local Kajiya-Kay lobes, no Unity or game assets required.
 def op(oper,name,a,b,col):return arithmetic(g,oper,name,a,b,-180+225*col,-1710)
 P=label(g,'切线投影').outputs[0];N=label(g,'表面 与 视线').outputs['Normal'];H=label(g,'半向量').outputs[0]
 dot=node(g,'VectorMath','法线半角',-605,-1730);dot.operation='DOT_PRODUCT';seti(dot,0,N);seti(dot,1,H)
 bias=op('MULTIPLY','次级偏移',dot.outputs[1],.087,-1)
 u=op('ADD','次级投影',P,bias,0);q=op('MULTIPLY','次级投影平方',u,u,1)
 masked=op('MAXIMUM','次级非负',op('SUBTRACT','次级切向',1.,q,2),0.,3)
 seti(label(g,'银丝窄瓣'),0,masked)
 for l,i,v in [
 ('银丝窄瓣',1,185.),('柔丝宽瓣',1,30.),('柔光权重',1,.60),('窄光权重',1,.79),('丝光错位',1,-.21),
 ('深银至银灰',1,c3(.256,.229,.27)),('深银至银灰',2,c3(.603,.54,.564)),('柔白亮面',2,c3(.823,.757,.762)),
 ('沿发流分束',1,c3(.744,.745,.805)),('沿发流分束',2,c3(1.108,1.106,1.1)),
 ('结构边缘',2,c3(.31,.276,.372)),('分缝衰减',1,.60),('珠光反射',2,c3(1.25,1.19,1.225)),
 ('轮廓截面',2,.365),('银蓝轮廓',2,c3(1.22,1.123,1.25))]:seti(label(g,l),i,v)
 for j in [0,1]:
  slot=group(tree('0538',j),'55 · 银白')
  for i,v in enumerate([.73,.54,.83,.89]):seti(slot,i,v)
 # Fix straight fringe transition: use smooth height IN HEAD SPACE, no material-slot step at crown.
 t=tree('0538',1)
 xyz=node(t,'SeparateXYZ','额发相对头高',-720,-1230)
 coord=node(t,'TexCoord','随头坐标',-955,-1210);coord.object=find(s.objects,'37 · 头部光照基准')
 seti(xyz,0,coord.outputs['Object'])
 ramp=node(t,'MapRange','眉骨附近渐透',-498,-1220);ramp.interpolation_type='SMOOTHSTEP';ramp.clamp=True
 for i,a in enumerate([xyz.outputs[2],1.578,1.514,0.,.154]):seti(ramp,i,a)
 seti(next(n for n in t.nodes if n.type=='MIX_SHADER' and any(l.from_node.type=='BSDF_TRANSPARENT' for l in n.inputs[2].links)),0,ramp.outputs[0])
def pigment():
 t=tree('0010',1)
 for title,factor in [('琥珀外晕',.744),('24 · 琥珀透光',.979),('雾蓝层',.141)]:
  helper=label(t,title).inputs[0].links[0].from_node;assert helper.operation=='MULTIPLY';seti(helper,1,factor)
 for title,j in [('琥珀外晕',.83),('24 · 琥珀透光',.81),('星瞳聚光',.82)]:
  n=label(t,title)
  for idx in range(4):n=n.inputs[0].links[0].from_node
  assert n.operation=='MULTIPLY' and n.type=='VECT_MATH',n.name
  v=n.inputs[1].default_value;seti(n,1,(v[0]*j,v[1]*j,0))
 for l,i,color in [('24 · 逆光靛边',1,c3(.038,.036,.203)),('24 · 金色透光',1,c3(1.24,.898,.021)),('24 · 琥珀透光',2,c3(1.04,.726,.026)),('深蓝瞳孔',2,c3(.017,.014,.081))]:seti(label(t,l),i,color)
 seti(label(iris,'瞳面折光'),2,c3(.676,.685,.86))
 seti(label(iris,'上睑透射带'),4,.81)
 seti(label(iris,'水面'),2,c3(.30,.36,.64))
 for j,c in [(0,c3(.018,.011,.054)),(1,c3(.035,.023,.181)),(2,c3(.818,.77,1.)),(6,c3(.231,.193,.592))]:
  n=label(tree('0422',j),'37 · 靛紫与霜银');seti(n,2,c);seti(n,0,.63 if j!=2 else .45)
 seti(next(n for n in tree('0010',3).nodes if n.type=='EMISSION'),0,c3(.187,.040,.044))
 # Preserve blush and smooth out a harsh nose patch. Match warm shadows to the original artwork.
 seti(label(cheek,'鼻下色温'),2,c3(.973,.935,.93))
 seti(label(cheek,'颊面 · 冷暖二分'),1,c3(.882,.78,.792));seti(label(cheek,'颊面 · 冷暖二分'),2,c3(1.043,1.008,.984))
 seti(label(cheek,'变宽暗缘'),4,.67)
 seti(label(cheek,'暖色细缘'),2,c3(.677,.446,.481))
 seti(label(cheek,'眼窝淡紫半影'),2,c3(.992,.945,.959))
 if label(tree('0010',0),'肤色基调').inputs[2].is_linked==False:seti(label(tree('0010',0),'肤色基调'),2,c3(.972,.948,.946))
if tag!='R0':
 fit(strand);pigment()
s.frame_set(171);update()



def glint():
 # Restrict to the two head ornaments. Do not change any shared clothing metal.
 new={}
 for o in list(s.objects):
  if o.type!='MESH' or o.hide_render or not str(o.get('id524','')).isdigit() or not (540<=int(o.get('id524'))<=558):continue
  for j,m in enumerate(list(o.data.materials)):
   if not m.name.startswith(('34 · 氧化银','34 · 发饰')):continue
   if m.name not in new:
    q=new[m.name]=m.copy();silver='铂银' in m.name;q.name='55 · 星芒 / '+('铂银' if silver else '钛')
    nt=q.node_tree;point(nt,'34 · 光照方向',light)
    label(nt,'保留局部饰品配色').outputs[0].default_value=c3(.704,.656,.633) if silver else c3(.222,.22,.287)
    seti(label(nt,'环境亮度'),1,.63 if silver else .28)
    seti(label(nt,'定向高光'),1,.935);seti(label(nt,'定向高光'),4,.76)
    seti(label(nt,'反射下沿'),1,.14);seti(label(nt,'反射下沿'),2,.266)
    seti(label(nt,'边缘织物反射'),3,.395)
   o.data.materials[j]=new[m.name]
 assert len(new)==2
def temper():
 seti(label(strand,'分缝衰减'),1,.71)
 seti(label(strand,'珠光反射'),2,c3(1.13,1.059,1.103))
 seti(label(strand,'柔白亮面'),2,c3(.773,.703,.714))
 seti(label(strand,'柔光权重'),1,.44)
 seti(label(strand,'窄光权重'),1,.665)
 seti(label(strand,'银丝窄瓣'),1,230)
 seti(label(strand,'深银至银灰'),1,c3(.209,.198,.236))
 seti(label(strand,'深银至银灰'),2,c3(.613,.548,.56))
 seti(label(strand,'内衬与后颈冷反光'),1,c3(.657,.661,.752))
 seti(label(strand,'结构边缘'),2,c3(.263,.227,.29))
 seti(label(strand,'层间软影'),0,label(strand,'边界 / 发层遮挡 / 距离').outputs[1])
 for j in (0,1):
  n=group(tree('0538',j),'55 · 银白')
  seti(n,1,.68);seti(n,2,.77)
 seti(label(tree('0538',1),'眉骨附近渐透'),4,.098)
 # Reduce the upper fringe white against the indigo lashes.
 seti(label(tree('0422',2),'37 · 靛紫与霜银'),2,c3(.605,.541,.886))
 seti(label(tree('0422',2),'37 · 靛紫与霜银'),0,.68)
 seti(label(cheek,'暖色细缘'),2,c3(.588,.389,.404))
 seti(label(cheek,'鼻梁反射'),2,c3(1.027,1.027,1.021))
 seti(label(cheek,'鼻下色温'),2,c3(.977,.953,.957))
 seti(label(tree('0010',0),'肤色基调'),2,c3(.979,.95,.934))
 glint()
if tag not in ('S1','R0'):temper()
s.frame_set(171);update()



def balance():
 # Use the actual studio direction only in skin shared by the neck and the upper body.
 # The armature, joint masks and collar material stay unchanged.
 material=mat('0009',0)
 assert material in list(mat_ for mat_ in obj('0972').data.materials)
 assert material not in {m for a in bpy.data.scenes if a!=s for o in a.objects if o.type=='MESH' for m in o.data.materials}
 skin=clone(group(material.node_tree,'34 · 肤色与接触影').node_tree,'肩颈 · 接触与天光')
 point(skin,'34 · 光照方向',light)
 point(material.node_tree,'34 · 肤色与接触影',skin)
 seti(label(skin,'关节冷暖过渡'),1,c3(.984,.853,.824));seti(label(skin,'关节冷暖过渡'),2,c3(1.105,1.078,1.044))
 seti(label(tree('0010',6),'29 · 眼白漫反射'),0,.26)
 seti(label(tree('0010',6),'睑下阴影'),2,c3(.474,.453,.634))
 seti(label(cheek,'变宽暗缘'),4,.72)
 seti(label(strand,'分缝衰减'),1,.54)
 seti(label(strand,'深银至银灰'),2,c3(.625,.574,.59))
 seti(label(strand,'次级偏移'),1,-.061)
 seti(label(strand,'柔光权重'),1,.54)
 seti(label(strand,'窄光权重'),1,.757)
 seti(label(strand,'丝光错位'),1,-.172)
 seti(label(strand,'轮廓截面'),2,.29)
 for j in (0,1):
  n=group(tree('0538',j),'55 · 银白')
  seti(n,1,.48)
 # Directional rim with an internal contour. Retain both colour and light-facing detail on the bright side.
 g=strand
 lightdot=label(g,'迎光量').outputs[1]
 sh=node(g,'MapRange','轮廓逆光权重',590,-2220);sh.interpolation_type='SMOOTHSTEP';sh.clamp=True
 for j,z in enumerate((lightdot,-.22,.45,1.14,.55)):seti(sh,j,z)
 m=arithmetic(g,'MULTIPLY','逆光侧与发边遮罩',label(g,'轮廓光强度').outputs[0],sh.outputs[0],950,-2260)
 m.node.use_clamp=True
 seti(label(g,'银蓝轮廓'),0,m)
 edge=label(g,'边界 / 发层遮挡 / 距离').outputs[1]
 weight=arithmetic(g,'MULTIPLY','内层轮廓',label(g,'细窄轮廓').outputs[0],edge,1200,-2530)
 mix=node(g,'MixRGB','细线 · 内层冷灰',1570,-2310);mix.blend_type='MULTIPLY'
 seti(mix,0,weight);seti(mix,1,label(g,'银蓝轮廓').outputs[0]);seti(mix,2,c3(.343,.284,.373))
 seti(next(n for n in g.nodes if n.type=='GROUP_OUTPUT'),0,mix.outputs[0])
if tag not in ('S1','S2','R0'):balance()
s.frame_set(171);update()



if tag in ['C1','H1','H2']:
 # Match the existing lighting checks when using render preview. Leave the production camera unchanged.
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.preview_samples=12;s.cycles.use_preview_denoising=True
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.gamma=1;s.view_settings.exposure=0
 s.render.filepath='//../Temp/'+tag+'_'
 s['V55_review']=tag+' · 头部材质工作副本。主光沿用 13 · Studio.001 的 KeyX34 / KeyY34 / KeyZ34。表情高光读取 0010 本体形态键。'
 s['V55_source']='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
   rv=sp.region_3d;rv.view_location=(0,0,1.39);rv.view_distance=.69;rv.view_perspective='ORTHO';rv.view_rotation=Euler((radians(89),0.,radians(-9)),'XYZ').to_quaternion()
 s.frame_set(171);update()



if tag in ['H1','H2']:
 exec((base/'Tools/temple55.py').read_text('utf8'))

