import sys,bpy,hashlib,numpy as np,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
KEYS='Dress 0940 0938 0939 0935 0936 0941 0942 0937 0948 0949 0950'.split()
def apply(s,o):
 images={}
 for p in sorted((root/'Textures/Cloth').glob('*.png')):
  im=bpy.data.images.load(str(p),check_existing=False)
  im.name='KS541_'+p.name;im.colorspace_settings.name='Non-Color';im.pack()
  assert hashlib.sha256(im.packed_file.data).hexdigest()==hashlib.sha256(p.read_bytes()).hexdigest()
  images[p.stem]=im
 assert len(images)==6
 for k in KEYS:
  create(s,o[k],k,images)
 import cloth541grainfit
 cloth541grainfit.apply(s,o)
 bpy.context.view_layer.update()
def create(s,obj,k,images):
 satin=k in ('Dress','0935','0936','0937','0948','0949','0950')
 name='Pearl'if satin else 'Indigo'
 pitch=.62 if k=='Dress' else (.81 if not satin else (.5 if k in ('0948','0949','0950')else .595))
 if obj.data.users>1:obj.data=obj.data.copy()
 me=obj.data;orig=me.uv_layers.active_index;ren=next(x.name for x in me.uv_layers if x.active_render)
 chart=np.load(root/'Temp'/('clothUV_'+k+'.npz'));pp=float(chart['ppm']);res=float(chart['res']);a=chart['uv']
 assert len(a)==len(me.loops),(k,len(a),len(me.loops))
 uv=me.uv_layers.new(name='KS_Textile541',do_init=False);uv.data.foreach_set('uv',a.astype('f').ravel())
 me.uv_layers[ren].active_render=True;me.uv_layers.active_index=orig;me.update()
 mat=me.materials[0].copy();mat.name='V54.1 · '+k+' / '+('藏蓝丝缎折边' if k=='0937' else '月白细缎'if satin else '深蓝人字纹')
 me.materials[0]=mat
 tree=mat.node_tree;N=tree.nodes;link=tree.links.new
 spec=next(n for n in N if n.type=='BSDF_PRINCIPLED');emi=next(n for n in N if n.type=='EMISSION');bump=next((n for n in N if n.type=='BUMP'),None)
 if k in ('Dress','0940'):
  for j,(dest,sock) in enumerate(((spec,'Base Color'),(emi,'Color'))):
   link(N['保留原色 '+str(j+1)].inputs[1].links[0].from_socket,dest.inputs[sock])
  old=N['织纹切线法线'].parent
  for n in list(N):
   if n.parent==old:N.remove(n)
  N.remove(old)
 origin=spec.location.copy()
 fr=N.new('NodeFrame');fr.label='V54.1 · '+name+' / KS_Textile541';fr.location=(origin.x-2200,origin.y-1800)
 def node(kind,label,x,y):
  n=N.new('ShaderNode'+kind);n.label=n.name=label;n.parent=fr;n.location=(x,y);return n
 def feed(sock,v):
  if isinstance(v,(float,int)):sock.default_value=v
  else:link(v,sock)
 def scalar(op,label,v,w,x,y):
  a=node('Math',label,x,y);a.operation=op;feed(a.inputs[0],v);feed(a.inputs[1],w);return a.outputs[0]
 control=node('Value','V54.1 · 面料强度 0–1',0,300);control.outputs[0].default_value=1.0
 uvn=node('UVMap','独立裁片 UV',0,0);uvn.uv_map='KS_Textile541'
 tile=node('VectorMath','物理密度 · 64 根纱线',230,30);tile.operation='SCALE';link(uvn.outputs[0],tile.inputs[0])
 tile.inputs['Scale'].default_value=res/pp/(64*pitch)
 def tex(role,x,y,repeat):
  im=images[name+'_'+role]
  n=node('TexImage',name+' · '+role,x,y);n.image=im;n.interpolation='Cubic';n.extension='REPEAT'if repeat else 'EXTEND'
  link(tile.outputs[0] if repeat else uvn.outputs[0],n.inputs[0]);return n.outputs[0]
 base=tex('Yarn',460,0,True);normal=tex('NormalGL',460,390,True);mask=tex('Tailor',460,-345,False) if k in ('Dress','0940') else None
 sep=node('SeparateColor','明度 / 粗糙度 / 经纬',760,0);link(base,sep.inputs[0])
 if mask:zone=node('SeparateColor','上身 / 下摆 / 腰带',760,-360);link(mask,zone.inputs[0])

 guide=node('Value','相机采样 · 像素每毫米',700,740)
 guide.outputs[0].default_value=1.
 driv=guide.outputs[0].driver_add('default_value').driver
 for key,path in [('rx','render.resolution_x'),('ry','render.resolution_y'),('pct','render.resolution_percentage'),('span','camera.data.ortho_scale')]:
  v=driv.variables.new();v.name=key;v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=s;v.targets[0].data_path=path
 driv.expression='max(rx,ry)*pct/(100000*max(0.01,span))'
 info=node('NewGeometry','视线与原始面',620,1280)
 dot=node('VectorMath','斜面采样率',840,1260);dot.operation='DOT_PRODUCT'
 link(info.outputs['Normal'],dot.inputs[0]);link(info.outputs['Incoming'],dot.inputs[1])
 absn=scalar('ABSOLUTE','双面',dot.outputs['Value'],0.,1030,1130)
 px=scalar('MULTIPLY','每纱线采样',guide.outputs[0],pitch,970,780)
 foot=scalar('MULTIPLY','有效纱宽',px,absn,1230,920)
 fade=node('MapRange','亚像素抑制',1450,915);fade.clamp=True;fade.interpolation_type='SMOOTHERSTEP'
 link(foot,fade.inputs[0])
 for idx,q in enumerate([.68,3.35,.027,1.]):fade.inputs[idx+1].default_value=q
 g=fade.outputs[0]
 if mask:
  a=scalar('MULTIPLY','上片',zone.outputs[0],.12,970,-300)
  h=scalar('MULTIPLY','摆缘',zone.outputs[1],.23,970,-500)
  w=scalar('MULTIPLY','腰部',zone.outputs[2],-.14,970,-700)
  v=scalar('ADD','局部响应',scalar('ADD','片区合成',a,h,1180,-330),w,1390,-420)
  v=scalar('ADD','布纹底量',v,.83,1600,-420)
  g=scalar('MULTIPLY','纱线采样衰减',g,v,1630,500)
 amt=scalar('MULTIPLY','面料混合',g,control.outputs[0],1810,300)
 value=scalar('SUBTRACT','纱线起伏',sep.outputs[0],.5,980,-10)
 axis=scalar('SUBTRACT','经纬对比',sep.outputs[2],.5,1180,160)
 axis=scalar('MULTIPLY','浮线明度',axis,.13,1400,150)
 value=scalar('ADD','线迹',value,axis,1600,120)
 value=scalar('MULTIPLY','布纹显色',value,.189 if satin else .27,1820,120)
 value=scalar('ADD','保持底色',value,1.,2030,120)
 for j,(node0,sock) in enumerate(((spec,'Base Color'),(emi,'Color'))):
  src0=node0.inputs[sock].links[0].from_socket
  n=node('MixRGB','保留原色 '+str(j+1),2250,100-j*250);n.blend_type='MULTIPLY'
  link(amt,n.inputs[0]);link(src0,n.inputs[1]);link(value,n.inputs[2]);link(n.outputs[0],node0.inputs[sock])
 r=spec.inputs['Roughness'].default_value
 rough=scalar('SUBTRACT','粗糙度差量',sep.outputs[1],r,1180,-80)
 rough=scalar('MULTIPLY','粗糙度混合',rough,amt,2030,-500)
 rough=scalar('ADD','粗糙度',rough,r,2250,-500)
 link(rough,spec.inputs['Roughness'])
 nm=node('NormalMap','织纹切线法线',2240,380);nm.uv_map='KS_Textile541'
 link(normal,nm.inputs['Color']);link(scalar('MULTIPLY','微表面强度',amt,.24 if satin else .34,2000,360),nm.inputs['Strength'])
 link(nm.outputs['Normal'],(bump or spec).inputs['Normal'])
 mat['KS_V541']=name
 print(name,pp,len(me.loops),flush=True)

 mat['pitch_mm']=pitch;mat['reference_ppm']=pp
 mat['chart_count']=int(chart['charts'])
 mat['axis']=list(chart['axis'])
