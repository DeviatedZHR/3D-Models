from render52 import *
import numpy as np
import math
def col(hex):
 return tuple(((int(hex[i:i+2],16)/255.+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def trims():
 arr=[]
 for title,s,met,rough in [
  ('01 藏蓝斜纹带','193572',.16,.56),('02 香槟星芯','e9c389',.68,.26),('03 月银嵌线','b0c8e0',.52,.32),('04 霜白缎','edf0f5',.10,.46),
  ('05 暮粉','dfbbcc',.07,.51),('06 冰蓝丝线','7aa7d7',.27,.36),('07 雾蓝衬','546b96',.10,.58)]:
  m=B.materials.new('V52 · '+title);m.use_nodes=True;m.diffuse_color=col(s)
  n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=col(s);n.inputs['Metallic'].default_value=met;n.inputs['Roughness'].default_value=rough
  n.inputs['Emission Color'].default_value=col(s);n.inputs['Emission Strength'].default_value=.26 if met<.5 else .34
  if met<.5:n.inputs['Sheen Weight'].default_value=.17
  arr.append(m)
 return arr
def hem(p,theta,i):
 # Support for a second UV set. Interpolate bottom edge from the lowest vertices on each radial strip.
 n=144;levels=np.linspace(-np.pi,np.pi,n,endpoint=False);z=p[:,2]
 ok=z<(927 if i==940 else 866)
 sampled=[]
 for a in levels:
  delta=np.abs((theta[ok]-a+math.pi)%(2*math.pi)-math.pi)
  cost=z[ok]+np.maximum(0,delta-.029)*163.
  sampled.append(min(cost))
 h=np.array(sampled)
 h=(np.roll(h,1)+2*h+np.roll(h,-1))*.25
 return np.interp(theta,levels,h,period=2*np.pi)
def follow(o,q,i):
 me=o.data;old=me.uv_layers.active_index
 layer=me.uv_layers.new(name='V52_Thread',do_init=False)
 p=q.astype(float)*1000;x,y,z=p.T
 if i in [940,946,944,975]:
  a=np.arctan2(x,-y-15);u=a/(2*math.pi)+(.0 if i==940 else .5)
  if i in (940,946):
   base=hem(p,a,i)
   t=np.clip((z-930)/168,0,1);t=t*t*(3-2*t)
   off=(1-t)*base+t*(846 if i==940 else 780)
   v=(z-off)/600.
  else:
   v=(z-750)/600
 else:
  # local length and circumference around the sleeve axis 
  xx=np.abs(x)-108;zz=z-1340
  a=np.arctan2(.735*xx+.678*zz,-(y-24))
  u=.5+a/(2*math.pi)
  v=(400.-(.678*xx-.735*zz))/320
 ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
 uv=np.stack([u%1,v],1)[ids]
 # Keep quads and triangles continuous across the periodic U seam.
 starts=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',starts)
 m=np.maximum.reduceat(uv[:,0],starts)-np.minimum.reduceat(uv[:,0],starts)>.5
 mask=np.repeat(m,np.diff(np.r_[starts,len(ids)]))&(uv[:,0]<.5)
 uv[mask,0]+=1.
 layer.data.foreach_set('uv',uv.astype('f').ravel())
 me.uv_layers.active_index=old;me.uv_layers[old].active_render=True
 return [float(x)for x in (u.min(),u.max(),v.min(),v.max())]
def patch(m,kind):
 # Original colour atlas and lighting graph remain in place. Supplement both the NPR and diffuse branches.
 t=m.node_tree;l=t.links.new
 orig=t.nodes.get('Emission');bs=t.nodes.get('Principled BSDF')
 def node(name,x,y,title=''):
  n=t.nodes.new('ShaderNode'+name);n.location=(x,y)
  if title:n.label=title
  return n
 def setin(slot,v):
  if hasattr(v,'node'):l(v,slot)
  else:slot.default_value=v
 def mathn(op,a,b,x,y):
  n=node('Math',x,y);n.operation=op;setin(n.inputs[0],a);setin(n.inputs[1],b);return n.outputs[0]
 uv=node('UVMap',-1550,-1010,'Follow fitted panels');uv.uv_map='V52_Thread'
 u=uv.outputs[0]
 sep=node('SeparateXYZ',-1250,-1320);l(u,sep.inputs[0])
 coords=sep.outputs
 levels={'Coat':(260,150),'Dress':(280,165),'Sleeve':(92,86),'Rib':(222,125),'Inset':(246,152)}
 # Analytic crossed threads. Moderate contrast at portrait scale.
 w=[]
 for j,r in enumerate(levels[kind]):
  y=-1330-j*195
  p=mathn('MULTIPLY',coords[j],2*math.pi*r,-1020,y)
  wave=mathn('SINE',p,0,-820,y)
  w.append(wave)
 woven=mathn('MULTIPLY',w[0],w[1],-601,-1430)
 grain=mathn('MULTIPLY',woven,.19,-380,-1430)
 if kind=='Rib':grain=mathn('MULTIPLY',w[0],.5,-380,-1650)
 val=mathn('ADD',grain,.53,-170,-1430)
 gain=mathn('MULTIPLY',val,.18 if kind=='Rib' else .154,40,-1430)
 gain=mathn('ADD',gain,.89 if kind=='Rib' else .916,258,-1430)
 factors=[];emb=val
 if kind in ['Coat','Dress','Sleeve']:
  path=D/'Materials'/(kind+'.png');im=B.images.load(str(path),check_existing=False)
  im.name='V52 · '+kind+' · RGB thread mask';im.colorspace_settings.name='Non-Color';im.pack()
  tex=node('TexImage',-1210,-855,'R shadow    G satin    B bright');tex.image=im;tex.interpolation='Linear';tex.extension='REPEAT';l(u,tex.inputs[0])
  split=node('SeparateColor',-860,-865);l(tex.outputs[0],split.inputs[0]);rgb=split.outputs
  palette={'Dress':[('445b99',.41),('5a85b9',.53),('edc887',.69)],'Coat':[('0a1741',.65),('699de5',.56),('c2e0ff',.82)],'Sleeve':[('071d52',.58),('779bcf',.44),('bad3ee',.69)]}
  for j,(hex,f)in enumerate(palette[kind]):
   factors.append((mathn('MULTIPLY',rgb[j],f,-560,-780-j*145),col(hex)))
  emb=mathn('ADD',val,rgb[1],-25,-1190)
  emb=mathn('ADD',emb,rgb[2],170,-1190)
  emb=mathn('SUBTRACT',emb,rgb[0],390,-1190)
 if kind=='Rib':
  bs.inputs['Base Color'].default_value=col('e0e3f1')
  bs.inputs['Emission Color'].default_value=col('c2cde2');bs.inputs['Emission Strength'].default_value=.16
 if bs:
  bump=node('Bump',640,-1290,'Fine warp & weft');l(emb,bump.inputs['Height'])
  bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.00042
  l(bump.outputs[0],bs.inputs['Normal'])
  bs.inputs['Roughness'].default_value={'Rib':.74,'Coat':.71,'Dress':.48,'Inset':.63,'Sleeve':.72}[kind]
  bs.inputs['Sheen Weight'].default_value=.17 if kind=='Dress' else .11
 for j,dst in enumerate(([orig.inputs['Color']] if orig else [])+([bs.inputs['Base Color']]if bs else [])):
  src=dst.links[0].from_socket if dst.is_linked else dst.default_value[:]
  y=-650+j*350
  n=node('MixRGB',-240,y,'Woven underlay');n.blend_type='MULTIPLY';n.inputs[0].default_value=1.
  setin(n.inputs[1],src);l(gain,n.inputs[2]);out=n.outputs[0]
  for h,(amount,c)in enumerate(factors):
   n=node('MixRGB',-40+204*h,y,['Inset','Silk','Highlight'][h])
   l(amount,n.inputs[0]);l(out,n.inputs[1]);n.inputs[2].default_value=c;out=n.outputs[0]
  l(out,dst)
 m.name='V52 · '+kind+' · '+m.name.split('/')[-1].strip()
def textile(sc,Q):
 changed={};done=set()
 for i,kind in [(940,'Coat'),(946,'Dress'),(938,'Sleeve'),(939,'Sleeve'),(944,'Inset'),(975,'Rib')]:
  name='Game_%04d'%i;o=sc.objects[name]
  changed[i]=follow(o,Q[name],i)
  m=o.data.materials[0]
  if kind not in done:
   patch(m,kind);done.add(kind)
 return changed

