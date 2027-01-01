# Blender 5.3. Deltas over H2 only. All gradients are surface, light or view based.
def gg(prefix):return find(bpy.data.node_groups,'55 · '+prefix)
hair=gg('银白发束');head=gg('头部光向');cheek=gg('面部光影');iris=gg('虹膜')
def param(t,l,idx,v):seti(label(t,l),idx,v)
class Layer:
 def __init__(self,t,x,y):
  self.t=t;self.x=x;self.y=y
 def n(self,k,title,col,row=0):
  return node(self.t,k,title,self.x+col*232,self.y-row*330)
 def op(self,k,a,b,title,col,row=0):
  n=self.n('Math',title,col,row);n.operation=k;seti(n,0,a);seti(n,1,b);return n.outputs[0]
 def ramp(self,x,a,b,c,d,title,col,row=0):
  n=self.n('MapRange',title,col,row);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for i,v in enumerate((x,a,b,c,d)):seti(n,i,v)
  return n.outputs[0]
 def mix(self,k,mask,color,tint,title,col,row=0):
  n=self.n('MixRGB',title,col,row);n.blend_type=k
  for i,v in enumerate((mask,color,tint)):seti(n,i,v)
  return n.outputs[0]
 def out(self,color):
  n=next(n for n in self.t.nodes if n.type=='GROUP_OUTPUT')
  n.location=(color.node.location.x+260,color.node.location.y);seti(n,0,color)
def pearl():
 # View-normal projection with separate matcap masks, adapted from lilToon.
 # The wide reflection follows the crown. The narrower one glints only on exposed ridges.
 t=hair;L=Layer(t,2150,-610)
 geo=label(t,'表面 与 视线')
 n=L.n('VectorTransform','相机法线 · 银辉',0,0);n.vector_type='NORMAL';n.convert_from='WORLD';n.convert_to='CAMERA';seti(n,0,geo.outputs['Normal'])
 uv=L.n('SeparateXYZ','反光投影',1,0);seti(uv,0,n.outputs[0])
 tex=L.n('TexCoord','随发相对坐标',0,1);tex.object=find(s.objects,'37 · 头部光照基准')
 p=L.n('SeparateXYZ','头部局部坐标',1,1);seti(p,0,tex.outputs['Object'])
 front=L.ramp(p.outputs[2],1.482,1.561,0.,1.,'冠顶分层',2,2)
 x=L.op('MULTIPLY',p.outputs[0],p.outputs[0],'弧线横距',2,1)
 y=L.op('MULTIPLY',x,2.15,'两侧略低',3,1)
 z=L.op('ADD',p.outputs[2],y,'刘海柔弧',4,1)
 turn=L.op('MULTIPLY',uv.outputs[1],.019,'转头 · 高光错位',3,0)
 band=L.op('ADD',turn,z,'随视角偏移',5,1)
 dist=L.op('SUBTRACT',band,1.594,'额发反光中心',6,1)
 r=L.op('ABSOLUTE',dist,0.,'带宽距离',7,1)
 ridge,exposure,height=label(t,'束脊 / 外层 / 高度').outputs[:3]
 edge,occ,span=label(t,'边界 / 发层遮挡 / 距离').outputs[:3]
 depth=L.ramp(occ,.033,.48,1.,.06,'阴影抑制',5,2)
 shine=L.op('MULTIPLY',depth,exposure,'外侧发束',6,2)
 tone=L.ramp(ridge,.34,.75,.1,1.,'亮面选区',7,2)
 glints=L.op('MULTIPLY',shine,tone,'断续丝光',8,2)
 soft=L.ramp(r,.0025,.022,.38,0.,'散射 · 宽',8,1)
 inner=L.ramp(r,.0006,.006,.39,0.,'银光 · 细',8,0)
 white=L.op('ADD',soft,inner,'银光双层',9,1)
 mask=L.op('MULTIPLY',white,glints,'丝光强度',10,1)
 basecolor=label(t,'细线 · 内层冷灰').outputs[0]
 a=L.mix('SCREEN',mask,basecolor,c3(1.05,.99,1.1),'发束碎光',11,1)
 # Split boundary and overlap masks, attenuate near the luminous contour.
 face=label(t,'法线掠角').outputs[1]
 sep=L.ramp(edge,.78,1.,0.,.85,'束缝深浅',3,3)
 oc=L.ramp(occ,.012,.29,.38,1.,'被遮发束',4,4)
 weight=L.op('MULTIPLY',sep,oc,'束根分界',5,3)
 ink=L.ramp(face,.038,.23,.88,0.,'发丝内缘',5,5)
 deep=L.ramp(occ,.01,.18,.48,1.,'轮廓透光',6,5)
 edgeInk=L.op('MULTIPLY',ink,deep,'细缘羽化',7,5)
 fine=L.op('MAXIMUM',weight,edgeInk,'中灰轮廓',8,4)
 soften=L.op('MULTIPLY_ADD',front,.32,'发尾自然淡出',8,3);seti(soften.node,2,.68)
 line=L.op('MULTIPLY',fine,soften,'浓淡过渡',9,4)
 result=L.mix('MULTIPLY',line,a,c3(.111,.082,.153),'淡紫灰 · 层次线',12,1)
 L.out(result)
 param(t,'分缝衰减',1,.31);param(t,'柔光权重',1,.43);param(t,'窄光权重',1,.61)
 param(t,'柔白亮面',2,c3(.794,.731,.745))
 param(t,'深银至银灰',1,c3(.236,.208,.242))
 param(t,'深银至银灰',2,c3(.651,.586,.591))
 param(t,'银蓝轮廓',2,c3(1.78,1.56,1.79))
 param(t,'内衬与后颈冷反光',1,c3(.593,.558,.626))
 param(tree('0538',1),'眉骨附近渐透',4,.049)
def features():
 # The visible outline, pupil geometry, eyelid contour and keys are immutable.
 t=tree('0010',1)
 for title,k in [('琥珀外晕',.82),('24 · 琥珀透光',.81),('星瞳聚光',.79)]:
  n=label(t,title)
  for _ in range(4):n=n.inputs[0].links[0].from_node
  assert n.operation=='MULTIPLY' and n.type=='VECT_MATH'
  u=n.inputs[1].default_value;seti(n,1,(u[0]*k,u[1]*k,0.))
 param(t,'24 · 琥珀透光',2,c3(1.18,.782,.022));param(t,'24 · 金色透光',1,c3(1.38,.971,.011))
 param(t,'深蓝瞳孔',2,c3(.032,.015,.112));param(t,'琥珀外晕',2,c3(.99,.755,.345))
 param(iris,'瞳面折光',2,c3(.524,.508,.762))
 param(iris,'上睑透射带',1,.57);param(iris,'上睑透射带',4,.87)
 param(iris,'下缘亮部',2,c3(1.015,1.026,1.235))
 # Eyelid silver is attenuated towards the roots, preserving the original taper weights.
 for j,shade,w in [(0,c3(.012,.007,.055),.83),(1,c3(.026,.016,.174),.76),(2,c3(.71,.618,.956),.78),(6,c3(.152,.136,.521),.66)]:
  for tr in {tree('0422',j),tree('0423',j)}:
   param(tr,'37 · 靛紫与霜银',2,shade);param(tr,'37 · 靛紫与霜银',0,w)
 for j,col in [(5,c3(.092,.05,.126)),(3,c3(.247,.036,.04))]:
  seti(next(n for n in tree('0010',j).nodes if n.type=='EMISSION'),0,col)
 param(tree('0010',6),'29 · 眼白漫反射',0,.25)
 param(tree('0010',6),'睑下阴影',2,c3(.562,.547,.744))
 face=tree('0010',0)
 for l,col in [('睫下暖色',(1.,.899,.934)),('鼻梁体积',(.981,.918,.903)),('鼻翼过渡',(1.,.962,.966)),('15 · 双颊暖反射',(1.037,.958,.952)),('额发遮光',(.974,.909,.942))]:
  param(face,l,2,c3(*col))
 param(cheek,'脸侧半影宽度',1,-.009);param(cheek,'脸侧半影宽度',2,.010)
 param(cheek,'暖色细缘',2,c3(.571,.295,.34))
 param(cheek,'颊面 · 冷暖二分',1,c3(.885,.738,.737))
 param(cheek,'颊面 · 冷暖二分',2,c3(1.025,.981,.96))
 param(cheek,'眼窝淡紫半影',2,c3(.986,.913,.955))
 param(cheek,'眼窝与衣缘接触',2,c3(.951,.812,.825))
 param(cheek,'鼻下色温',2,c3(.969,.921,.905))
 param(tree('0010',10),'15 · 唇角',1,c3(.195,.041,.052))
 param(tree('0010',10),'15 · 唇峰',1,c3(.491,.223,.221))
def highlight():
 for m in bpy.data.materials:
  if m.name.startswith('55 · 星芒 / '):
   q=m.node_tree;silver='铂银' in m.name
   label(q,'保留局部饰品配色').outputs[0].default_value=c3(.721,.654,.589) if silver else c3(.132,.109,.125)
   param(q,'反射下沿',1,.035);param(q,'反射下沿',2,.132)
   param(q,'受光高光',2,c3(1.18,1.135,1.09));param(q,'环境亮度',1,.62 if silver else .28)
   param(q,'定向高光',1,.961);param(q,'定向高光',4,.86)
   param(q,'保留实际灯光',0,.14)
pearl();features();highlight()
s.render.filepath='//../Temp/'+tag+'_'
s['V551_source']='8867268aabcaea762bcf025073fb294721f6f6ee70a0b8ad07221a20cfb79892'
s['V551_review']='V55.1 · '+tag+' | V55-H2 的面部与发束工作副本。眼部沿用 H2 形态键。0538 的最后一个键控制耳侧与发梢收束。'
s.frame_set(171);update()
