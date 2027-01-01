from studio import *
def smooth(x,a,b):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)
def wing(src,s):
 m=src.data
 p=co(m.vertices).astype(float)*1000
 # Connected component by welded position; leave centre, pendants and ribbon alone.
 links={}
 for v in m.edges:
  a,b=[tuple(p[j].round(3))for j in v.vertices]
  links.setdefault(a,set()).add(b);links.setdefault(b,set()).add(a)
 seed=tuple(p[p[:,0].argmax()].round(3));seen=set();stack=[seed]
 while stack:
  i=stack.pop()
  if i in seen:continue
  seen.add(i);stack.extend(links[i]-seen)
 select=np.array([tuple(q)in seen for q in p.round(3)])
 u=abs(p[:,0]);ext=u[select].max()
 assert select.sum()>1900
 # Feather the change beyond the ring, keeping the mounting centre fixed.
 q=p.copy();d=(1-s)*ext*np.maximum(0,(u-28.)/(ext-28.))*select
 q[:,0]-=np.sign(p[:,0])*d
 return (q*.001).astype('f'),dict(old_width=float(np.ptp(p[select,0])),width=float(np.ptp(q[select,0])),moved=int((d>0).sum()),ratio=s)
def satin(ob,ref):
 m=ob.data
 p=co(ref.data.vertices).astype(float)*1000;x,y,z=p.T
 m.calc_loop_triangles();f=np.array([t.vertices[:]for t in m.loop_triangles])
 v=18.16639-y;u=abs(x);theta=np.rad2deg(np.arctan2(v,u));r=np.hypot(v,u)
 def top(sign,t):
  a=np.deg2rad(t);d=v*np.cos(a)-sign*x*np.sin(a)
  ids=f.ravel();other=np.roll(f,-1,1).ravel()
  pick=(d[ids]<0)!=(d[other]<0)
  i=ids[pick];j=other[pick];l=-d[i]/(d[j]-d[i])
  w=p[i]+l[:,None]*(p[j]-p[i]);w=w[w[:,0]*sign>0]
  return w[:,2].max()
 angles=np.arange(-24,89,2)
 limit=np.zeros(len(p))
 for sign in [1,-1]:
  zone=sign*x>=0
  limit[zone]=np.interp(theta[zone],angles,[top(sign,t)for t in angles])
 prof=(limit-z).clip(-15,100)
 weight=smooth(theta,-22,3)*smooth(theta,88,64)*smooth(z,1280,1322)
 a=m.attributes.new('V523_Roll','FLOAT_VECTOR','POINT')
 a.data.foreach_set('vector',np.stack([prof,weight,r],1).astype('f').ravel())
 ma=m.materials[0].copy();m.materials[0]=ma;ma.name='V52.3 · 钴蓝 / 细缎折边 · '+ob.name[:2]
 nt=ma.node_tree;n=nt.nodes;link=nt.links.new
 def node(t,x,y,label):
  o=n.new('ShaderNode'+t);o.location=(x,y);o.label=label;return o
 # Retain the existing texture, ambient occlusion and lighting. Narrow the broad shoulder highlight.
 n['Map Range.006'].inputs[3].default_value=.006
 n['Map Range.007'].inputs[2].default_value=.062
 n['Map Range.007'].inputs[3].default_value=.105
 n['Mix Shader'].inputs[0].default_value=.070
 n['Principled BSDF'].inputs['Roughness'].default_value=.72
 source=n['Mix (Legacy).008']
 X,Y=source.location
 for s in ['Emission','Mix Shader','Material Output']:n[s].location.x+=1560
 a=node('Attribute',X,Y-410,'随动折边 · 参考轮廓');a.attribute_name='V523_Roll'
 sep=node('SeparateXYZ',X+210,Y-420,'距折边高度 / 有效区');link(a.outputs['Vector'],sep.inputs[0])
 def op(typ,x,y,l,u,v):
  h=node('Math',X+x,Y+y,l);h.operation=typ
  for ix,d in enumerate([u,v]):
   if isinstance(d,(int,float)):h.inputs[ix].default_value=d
   else:link(d,h.inputs[ix])
  return h.outputs[0]
 fold=op('SUBTRACT',396,-310,'内折脊线',sep.outputs[0],3.65)
 mag=op('ABSOLUTE',588,-310,'两侧衰减',fold,0.)
 fac=node('MapRange',X+782,Y-310,'亮带 / 微光');fac.interpolation_type='SMOOTHERSTEP'
 fac.inputs[2].default_value=3.15;fac.inputs[3].default_value=1;fac.inputs[4].default_value=0
 link(mag,fac.inputs[0])
 band=op('MULTIPLY',980,-325,'前片遮罩',fac.outputs[0],sep.outputs[1])
 w=op('MULTIPLY',1166,-325,'冷蓝缎光',band,.178)
 tone=node('MixRGB',X+430,Y+80,'领面 · 深蓝');tone.blend_type='MULTIPLY'
 link(sep.outputs[1],tone.inputs[0]);link(source.outputs[0],tone.inputs[1]);tone.inputs[2].default_value=(.53,.62,.785,1)
 rim=node('MixRGB',X+1370,Y+80,'折边 / 窄高光');rim.blend_type='ADD'
 link(w,rim.inputs[0]);link(tone.outputs[0],rim.inputs[1]);rim.inputs[2].default_value=(.135,.365,.96,1)
 link(rim.outputs[0],n['Emission'].inputs['Color'])
 m.update()