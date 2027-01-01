"""Continuous cloth panels. All measurements in mm. Print UVs are local to each panel."""
from rig import *
from materials import cloth
from math import sin,cos,pi,exp
from functools import lru_cache
def profile(xx,yy):
 x=np.array(xx,float);y=np.array(yy,float)
 w=np.diff(x);b=np.diff(y)/w;g=np.zeros(len(x));g[0]=b[0];g[-1]=b[-1]
 for i in range(1,len(x)-1):
  if b[i]*b[i-1]>0:
   g[i]=3*(w[i]+w[i-1])/((w[i-1]+2*w[i])/b[i-1]+(w[i]+2*w[i-1])/b[i])
 def spline(v):
  k=max(0,min(len(x)-2,np.searchsorted(x,v)-1));u=(v-x[k])/w[k]
  return (1-u)**2*((1+2*u)*y[k]+u*w[k]*g[k])+u*u*((3-2*u)*y[k+1]+(u-1)*w[k]*g[k+1])
 return spline
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def silkshape(s):
 first=s==-1
 depth=profile([0,3,8,17,40,60,80,110,135,160,205],[141.5,151,157.3,162.8,168.7,170,167,157.8,153.8,148.5,141])
 def face(u,t):
  # The shoulder of each petal flares before the oblique turned hem.
  lo=.36+4.31*(1-smooth((t-.097)/.08))+3.8*t**7+s*(1.3*sin(t*6.4)*smooth(t*6))
  hi=8.6+(62 if first else 67)*(1-(1-t)**1.55)+.25*sin(t*pi)
  q=t*((101 if first else 96)+u**1.07*(43 if first else 37)+6.4*sin(pi*u))
  x=lo+(hi-lo)*u
  ruffle=(3.15*sin(4.5*pi*u+.55)+1.82*sin(7*pi*u-.4))*sin(min(1,t*6)*pi/2)*exp(-2.2*t)
  bow=5.1*sin(u*pi)-3.4*u**3+1.6*sin(2*pi*u+1.7*t)
  d=depth(q)+ruffle+bow*smooth(t*6)+(1 if first else -.2)
  return x,q,d
 def panel(u,t):
  if t<=1:
   x,q,d=face(u,t)
   # Position on the flat area between gather and the return fold.
   mark=(38 if first else 40)+.215*(q-(93 if first else 88))
   tx=.5+s*(x-mark)/28;ty=.5-((q-(91 if first else 85))+.15*(x-mark))/42
  else:
   f=t-1
   x,q,d=face(u,1)
   goal=57 if first else 45
   x=x+(goal-x)*(.983*f**1.21)+sin(pi*f)*(1.2+u*1.4)
   q+=(.98*f+.02*f*f)*((184 if first else 196)-q)
   d=depth(q)+(d-depth(face(u,1)[1]))*(1-f)-5.0*(1-exp(-f*16))-1.7*sin(pi*f)+sin(u*3.1)*2*(1-f)
   tx=ty=-3.
  return (s*x,-d,1317-q),(tx,ty),min(1,q/191)
 return panel
def skyshape():
 marks=[0,.16,.34,.53,.70,.86,1]
 fx=profile(marks,[15,39,71,98,119,138,162]);fw=profile(marks,[6,22,26,25,19,11,1.1])
 fd=profile(marks,[149.6,148.6,131.4,121.5,116,109,107])
 def panel(u,t):
  a=u*2-1;w=fw(t);x=fx(t)+w*a
  h=1267-t*199+a*w*(.32+.28*sin(t*pi))+.95*sin(t*2*pi)
  d=fd(t)+(2.3*cos(pi*a*.86)-1.4*sin(2.5*pi*t)*a+2.9*sin(pi*t*1.8)*sin(pi*a))*smooth(w/16) - a*w*(.045+.21*t)
  dx=x-100;dy=1160-h
  v=.5+(dx*.847-dy*.531)/43
  r=.5-(dx*.531+dy*.847)/43
  return (x,-d,h),(v,r),t
 return panel
@lru_cache(None)
def panel(n,ink):
 blue=n=='0950';s=1 if n!='0949' else -1
 if blue:ink='Blue'
 func=skyshape() if blue else silkshape(s)
 ts=list(np.linspace(0,1,65))
 if not blue:ts.extend([1+x for x in [.004,.012,.025,.042,.063,.087]+list(np.linspace(.12,1,26))])
 verts=[];faces=[];uv=[];mats=[];weights=[];rim=[]
 cols=31
 for j,t in enumerate(ts):
  p0=func(0,t)[0];p1=func(1,t)[0]
  w=np.linalg.norm(np.array(p0)-p1)
  a=min(.044,.54/max(.8,w))
  us=[0,a]+list(np.linspace(1.9*a,1-1.9*a,cols-4))+[1-a,1]
  for k,u in enumerate(us):
   p,m,gradient=func(float(u),float(t));v=len(verts)
   verts.append([i/1000 for i in p]);uv.append(m);weights.append(gradient)
   if k==0 or k==cols-1:rim.append(v)
   if k==0 or j==0:continue
   indices=[v-cols-1,v-1,v,v-cols]
   faces.append(indices if s==1 else indices[::-1])
   mats.append(2 if k in [1,cols-1] or j==len(ts)-1 else 3 if k in [2,cols-2] else (1 if t>1 else 0))
 me=B.meshes.new(ink+' · '+n);me.from_pydata(verts,[],faces)
 for j in range(4):me.materials.append(cloth(ink,j))
 for f,slot in zip(me.polygons,mats):f.use_smooth=True;f.material_index=slot
 uvdata=me.uv_layers.new(name='Ink')
 xyz=np.asarray(uv,'f')[np.asarray(faces).ravel()]
 uvdata.data.foreach_set('uv',xyz.ravel());me.update()
 assert not me.validate(verbose=True)
 return me,weights,rim,cols
def bind(o,sc,n,weights,rim,cols):
 arm=next(m for m in sc.objects if m.type=='ARMATURE')
 if 'V36-Rigid-Chest'in o.vertex_groups:
  assert len(o.vertex_groups)==(1 if weights is None else 6)
 elif weights is None:
  g=o.vertex_groups.new(name='V36-Rigid-Chest')
  g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 else:
  code=int(n)
  ids=['V36-Rigid-Chest','V36-Ribbon' if n=='0950' else 'V36-Scarf.'+('L' if n=='0948' else 'R'),f'Silk_{code}_1',f'Silk_{code}_2']
  groups=[o.vertex_groups.new(name=k)for k in ids]
  for i,t in enumerate(weights):
   a=smooth((t-.035)/.32);b=smooth((t-.22)/.45);c=smooth((t-.52)/.47)
   for g,u in zip(groups,[1-a,a*(1-b),a*b*(1-c),a*b*c]):
    if u>1e-6:g.add([i],float(u),'REPLACE')
  o.vertex_groups.new(name='524_Hem').add(rim,1,'REPLACE')
  o.vertex_groups.new(name='524_Anchor').add(list(range(cols)),1,'REPLACE')
 for g in o.vertex_groups:
  assert g.name.startswith('524_') or g.name in arm.data.bones,g.name
 mod=o.modifiers.new('Skin','ARMATURE');mod.object=arm
 if weights is not None:
  mod=o.modifiers.new('缎带 · 微厚度','SOLIDIFY');mod.thickness=.00031;mod.offset=0;mod.material_offset_rim=2;mod.use_rim=True
