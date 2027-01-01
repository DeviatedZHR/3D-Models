from rig import *
from functools import lru_cache
def tone(s):
 rgb=[int(s[i:i+2],16)/255 for i in (0,2,4)]
 return (*[x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in rgb],1)
def material(name,base):
 m=B.materials.new('524 · '+name);m.diffuse_color=tone(base);m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 def node(typ,x,y,label):
  o=t.nodes.new('ShaderNode'+typ);o.label=label;o.location=(x,y);return o
 return m,node,t.links.new
def finish(node,link,color,factor,metal=0,rough=.5):
 ao=node('AmbientOcclusion',150,0,'结构阴影');ao.samples=5;ao.inputs[1].default_value=.012
 shade=node('MixRGB',390,155,'接触暗部');shade.blend_type='MULTIPLY';shade.inputs[0].default_value=.52 if metal else .38
 link(color,shade.inputs[1]);link(ao.outputs[0],shade.inputs[2])
 pb=node('BsdfPrincipled',670,80,'柔光');pb.inputs['Roughness'].default_value=rough;pb.inputs['Metallic'].default_value=metal
 link(shade.outputs[0],pb.inputs['Base Color'])
 if not metal:
  pb.inputs['Specular IOR Level'].default_value=.15
  pb.inputs['Sheen Weight'].default_value=.10
 emi=node('Emission',680,350,'色阶');link(shade.outputs[0],emi.inputs[0])
 mix=node('MixShader',1020,320,'工作室混光');mix.inputs[0].default_value=factor;link(emi.outputs[0],mix.inputs[1]);link(pb.outputs[0],mix.inputs[2])
 out=node('OutputMaterial',1260,320,'输出');link(mix.outputs[0],out.inputs[0])
def ramp(node,link,socket,table,x,y):
 r=node('ValToRGB',x,y,'反射色带');cr=r.color_ramp;cr.interpolation='EASE'
 cr.elements.remove(cr.elements[1])
 for i,(key,c) in enumerate(table):
  e=cr.elements.new(key) if i else cr.elements[0];e.position=key;e.color=tone(c)
 link(socket,r.inputs[0]);return r.outputs[0]
@lru_cache(None)
def plating(index):
 label,c=['锻银','亮边','侧面','靛蓝釉','浅金','凹线','银灰'][index],['B1AAB0','F6EEEC','595569','242443','CAA575','383243','968F95'][index]
 m,node,link=material('金属 / '+label,c)
 geo=node('NewGeometry',-1310,350,'表面方向')
 xf=node('VectorTransform',-1120,350,'摄影棚');xf.vector_type='NORMAL';xf.convert_from='WORLD';xf.convert_to='CAMERA';link(geo.outputs['Normal'],xf.inputs[0])
 dot=node('VectorMath',-900,350,'定向柔光');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.57,.82,.04)
 link(xf.outputs[0],dot.inputs[0])
 mp=node('MapRange',-680,330,'金属折面');mp.inputs[1].default_value=-1;link(dot.outputs['Value'],mp.inputs[0])
 table=[(0,'827787'),(.13,'AAA0A0'),(.27,'4A4757'),(.40,'867E86'),(.51,'514B57'),(.65,'867C86'),(.75,'FFF2EA'),(.803,'817479'),(.94,'DACAC3'),(1,'FFFDF8')]
 color=ramp(node,link,mp.outputs[0],table,-460,350)
 if index!=0:
  alt=node('MixRGB',-100,275,'镀层');alt.inputs[0].default_value=[0,.60,.70,.95,.60,.91,.44][index];alt.inputs[2].default_value=tone(c)
  link(color,alt.inputs[1]);color=alt.outputs[0]
 finish(node,link,color,.19 if index not in [3,5] else .08,.52,.31)
 return m
@lru_cache(None)
def texture(ink):
 im=B.images.load(str(D/'Ink'/(ink+'.png')),check_existing=False)
 im.name='524 · '+ink;im.pack();im.filepath='//../Ink/'+ink+'.png'
 return im
@lru_cache(None)
def cloth(ink,band):
 blue=ink=='Blue'
 c=['ABBEE6','748BB9','435781','CCD8F5'] if blue else ['F2EBF2','DAD1DA','9C94A8','FAF7FB']
 m,node,link=material(ink+' / '+['缎面','反折','包边','细缉线'][band],c[band])
 col=node('RGB',-760,230,'缎色');col.outputs[0].default_value=tone(c[band])
 result=col.outputs[0]
 if band==0:
  im=node('TexImage',-1040,60,'独立纹样');im.image=texture(ink);im.extension='CLIP';im.interpolation='Cubic'
  ma=node('MixRGB',-440,210,'蓝墨印花')
  link(im.outputs['Alpha'],ma.inputs[0]);link(result,ma.inputs[1]);link(im.outputs[0],ma.inputs[2]);result=ma.outputs[0]
  geom=node('NewGeometry',-710,-230,'反面')
  back=node('MixRGB',-120,170,'缎带里层');link(geom.outputs['Backfacing'],back.inputs[0]);link(result,back.inputs[1]);back.inputs[2].default_value=tone(c[1]);result=back.outputs[0]
 finish(node,link,result,.52 if not blue else .42,0,.54)
 return m
