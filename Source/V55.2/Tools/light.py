"""Cycles surface colour, directional backlight and a depth-aware highlight in the active B1 scene."""
exec((base/'Tools/helper.py').read_text('utf8'))
import numpy as np
def bind552():
 # The painted field uses posed F1 topology once, like UVs. No camera or pose is baked in.
 o=obj('0538');ev=evaluate(o);m=o.data
 p=np.array([ev.matrix_world@v.co for v in ev.data.vertices])*1000.
 x,y,z=p.T;u=abs(x)
 def S(a,b,v):
  w=np.clip((v-a)/(b-a),0,1);return w*w*(3-2*w)
 radius=np.hypot(x,(y-15)*.94)
 rear=S(-63,12,y)
 low=S(1598,1492,z)
 # unify interior strips into a few arcs behind the ear.
 inner=S(117,77,radius)*S(-63,-12,y)*S(1552,1470,z)
 sweep=rear*S(1656,1580,z)*(.28+.72*low)
 crest=1.-S(.17,.92,np.abs(np.sin((x+(z-1480)*x*.0021+7.)*.052)))
 band=S(47,110,y)*low*(.7-crest)
 vals=np.column_stack([sweep,inner,np.clip(.49+.12*band+.38*S(93,127,radius)-.12*low,0.,1.)])
 a=m.attributes.new(name='R1.Bob',type='FLOAT_VECTOR',domain='POINT')
 a.data.foreach_set('vector',np.ascontiguousarray(vals,np.float32).ravel())
 m.update()
 new=obj('R1.Sweeps').data
 arr=np.zeros((len(new.vertices),3),np.float32)
 j=np.arange(1312)%656/655
 arr[1312:,0]=.75-.48*S(.30,.8,j)
 arr[1312:,2]=.94-.07*j
 a=new.attributes.new(name='R1.Bob',type='FLOAT_VECTOR',domain='POINT')
 a.data.foreach_set('vector',arr.ravel());new.update()
def rim552():
 t=hair;L=Layer(t,6250,-460)
 def dot(a,b,txt,col,row):
  n=L.n('VectorMath',txt,col,row);n.operation='DOT_PRODUCT';seti(n,0,a);seti(n,1,b);return n.outputs[1]
 rim=find(s.objects,'轮廓光 · 星蓝')
 vec=L.n('CombineXYZ','552 · 星蓝入射方向',0,0)
 for i in range(3):drv(vec.inputs[i],[('p',*axis(rim,2,i))],'p')
 n=L.n('VectorMath','归一化光向',1,0);n.operation='NORMALIZE';seti(n,0,vec.outputs[0])
 light=n.outputs[0]
 geo=label(t,'表面 与 视线');inc=geo.outputs['Incoming'];nor=geo.outputs['Normal']
 v=dot(inc,light,'逆光与观察方向',2,0)
 edge=dot(nor,light,'束面与轮廓光',2,1)
 direct=L.ramp(edge,-.65,.74,.14,.67,'迎光侧透亮',3,1)
 back=L.ramp(v,-.92,.59,1.17,.12,'背向时收弱',3,0)
 watts=label(t,'场景主光').outputs[1]
 env=L.op('MULTIPLY',back,watts,'星蓝灯强',4,0)
 br=L.op('MULTIPLY',env,direct,'发缘定向遮罩',5,1)
 a=L.n('Attribute','后发 · 三层分色',0,3);a.attribute_name='R1.Bob'
 sep=L.n('SeparateXYZ','内衬 · 远近',1,3);seti(sep,0,a.outputs['Vector'])
 wide,inner,deep=sep.outputs[:3]
 # Quiet down grain and spiky highlights under the arc. Keep the outer fringe unchanged.
 pale=label(t,'发束纵深').outputs[0]
 soft=L.mix('MULTIPLY',.52,pale,c3(.91,.871,.93),'远侧灰紫',2,3)
 shade=L.mix('MIX',deep,c3(.226,.193,.242),soft,'低明度内层',3,3)
 amount=L.op('MULTIPLY',wide,.52,'聚束强度',4,4)
 shade=L.mix('MIX',amount,label(t,'丝缎留白').outputs[0],shade,'后发整束',5,3)
 under=L.op('MULTIPLY',inner,.91,'耳后收暗',5,4)
 shade=L.mix('MULTIPLY',under,shade,c3(.39,.353,.429),'耳后内衬',6,3)
 # Bring out the edge gradually. Grazing rays alone would illuminate every overlapped fringe.
 vis=label(t,'外侧发束').outputs[0]
 near=L.ramp(label(t,'法线掠角').outputs[1],.025,.435,1.,0.,'发丝掠角',3,2)
 lit=L.op('MULTIPLY',vis,near,'可见束边',4,2)
 lift=L.op('MULTIPLY',br,lit,'发丝透射',6,2)
 shade=L.mix('MIX',lift,shade,c3(1.37,1.035,1.30),'逆光 · 发束淡玫瑰',7,3)
 L.out(shade)
 # Expose the same light-dependent surface mask on the two materials.
 slot=t.interface.new_socket(name='552 · 银边',in_out='OUTPUT',socket_type='NodeSocketFloat')
 out=next(n for n in t.nodes if n.type=='GROUP_OUTPUT')
 smooth=L.ramp(edge,-.66,.72,.77,1.22,'主边缘光比',5,0)
 gate=L.op('MULTIPLY',env,smooth,'轮廓强度',6,0)
 p=label(t,'头部局部坐标')
 sky=L.ramp(p.outputs[2],1.459,1.599,.463,1.03,'梢端控光',4,-1)
 jaw=L.ramp(p.outputs[1],-.030,-.060,0.,.907,'近颊发丝透光',5,-1)
 mask=L.op('MAXIMUM',sky,jaw,'冠顶与耳前',6,-1)
 gate=L.op('MULTIPLY',gate,mask,'发缘随高度收光',7,-1)
 seti(out,slot.name,gate)
 param(t,'轮廓截面',2,.23);param(t,'银蓝轮廓',2,c3(1.18,1.064,1.21))
 A=s.view_layers[0].aovs.add();A.type='VALUE';A.name='SilverEdge'
 for m in obj('0538').data.materials:
  nt=m.node_tree;g=next(n for n in nt.nodes if n.type=='GROUP' and n.node_tree==t)
  a=nt.nodes.new('ShaderNodeOutputAOV');a.aov_name=A.name;a.label='发缘 · 定向光遮罩'
  a.location=(g.location.x+315,g.location.y-415);seti(a,'Value',g.outputs[slot.name])
 s.view_layers[0].use_pass_z=True
 s.render.use_compositing=True
def compositor552():
 # Depth-based screen edge. Two short Gaussian kernels prevent pixel stair-stepping on fine tips.
 T=bpy.data.node_groups.new('552 · 逆光发缘','CompositorNodeTree')
 s.compositing_node_group=T
 T.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 def n(kind,l,col,row):
  x=T.nodes.new(kind);x.label=l;x.width=194;x.location=(258*col,310*row);return x
 def op(k,l,a,b,x,y,clamp=False):
  q=n('ShaderNodeMath',l,x,y);q.operation=k;q.use_clamp=clamp;seti(q,0,a);seti(q,1,b);return q.outputs[0]
 def blur(a,w,l,x,y):
  q=n('CompositorNodeBlur',l,x,y);seti(q,0,a);q.inputs['Size'].default_value=(w,w);return q.outputs[0]
 def mix(k,fac,a,b,l,x,y):
  q=n('ShaderNodeMix',l,x,y);q.data_type='RGBA';q.blend_type=k;q.clamp_factor=True;q.clamp_result=False
  seti(q,0,fac);seti(q,6,a);seti(q,7,b);return q.outputs[2]
 layers=n('CompositorNodeRLayers','场景 · 发缘与深度',0,0);layers.scene=s;layers.layer=s.view_layers[0].name
 pixels=layers.outputs['Image'];energy=layers.outputs['SilverEdge']
 bg=op('GREATER_THAN','远景分离',layers.outputs['Depth'],50.,1,-1)
 slim=blur(bg,6.7,'近边过渡',2,-1)
 thin=op('MULTIPLY','银白硬芯',slim,4.15,3,-1,True)
 core=op('MULTIPLY','仅发丝与远景交界',energy,thin,4,0)
 haze=blur(core,24.,'柔光',5,-1)
 warm=op('MULTIPLY','微光幅度',haze,1.26,6,-1,True)
 line=mix('MIX',core,pixels,c3(1.21,1.043,1.219),'银白高光',5,1)
 glow=mix('ADD',warm,line,c3(.76,.47,.71),'淡粉紫散射',7,1)
 out=n('NodeGroupOutput','成像',8,1);seti(out,0,glow)
bind552();rim552();compositor552()
s['V552_基准']='V55.1-F1 · cf15011c2b13f51f827f18fb029aac1e5cfc5a45bf546b773d7d4e97c729c6a4'
s['V552_说明']='V552 · 侧后聚束 控制主发。新增 R1.Sweeps 由原有鬓发及后发骨控制。星蓝轮廓光方向和能量控制材质与外缘散射。'
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
  rv=sp.region_3d;rv.view_location=(0,-.006,1.474);rv.view_distance=.556;rv.view_perspective='ORTHO';rv.view_rotation=s.camera.matrix_world.to_quaternion()
s['V551_生效对象']='0010, 0012, 0422, 0423 同名形态键。F1 保留 V551 · 耳侧回弯与发梢收束 和 F1.SideLocks。'
s.render.filepath='//../Temp/'+tag+'_'
s.frame_set(171);update()
