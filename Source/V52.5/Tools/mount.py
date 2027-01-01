"""H2.1. All measurements in local millimetres, Y toward back, h above 1317.
The source arch retains face corners, UV and positions. New engraving samples the H0 alloy atlas."""
from rig import *
from math import pi,sin,cos,copysign
import bmesh
# Swatches in the source 4096x4096 PMX silver region. 9 and 10 select enamel and gold.
sw=[(2419,3338),(837,3218),(938,3251),(947,3352),(833,3305),(2519,3305),(2407,3311),(883,3315),(896,3221),(947,3352),(2419,3338)]
class Metal:
 def __init__(self):
  self.vs=[];self.fs=[];self.uv=[];self.slots=[];self.smooth=[];self.part=[];self.names=[]
 def start(self,title):
  self.names.append(title)
 def v(self,x,h,r,absolute=False):
  # Upper section rolls back to the neckline. End of each wing wraps around the lapel.
  d=130.75-.64*h-.00094*x*x-.0064*max(0,h-14)**2-.012*max(0,abs(x)-50)**2
  if h<0:d=130.75-.41*h-.00076*x*x-.0035*max(0,-h-37)**2
  if absolute:d=0
  self.vs.append((x*.001,-(d+r)*.001,(1317+h)*.001));return len(self.vs)-1
 def f(self,face,shade=0,smooth=True,uv=None):
  self.fs.append(face);self.smooth.append(smooth);self.part.append(len(self.names)-1)
  self.slots.append({9:1,10:2,11:3}.get(shade,0))
  if uv is None:uv=[(np.array(sw[min(shade,10)])+.5)/4096]*len(face)
  self.uv.extend(uv)
 def link(self,a,b,mat,smooth=True,closed=True):
  for i in range(0 if closed else 1,len(a)):
   self.f([a[i-1],a[i],b[i],b[i-1]],mat[i] if isinstance(mat,list) else mat,smooth)
 def band(self,rx,rz,profile,x=0,h=0,steps=160,power=1.0,skew=0):
  def curve(u):return copysign(abs(u)**power,u)
  rows=[]
  for off,r,j in profile:
   row=[]
   for i in range(steps):
    a=i*2*pi/steps;xx=curve(cos(a));zz=curve(sin(a))
    row.append(self.v(x+(rx+off)*xx+skew*zz,h+(rz+off)*zz,r))
   rows.append(row)
  for i,a in enumerate(rows):self.link(a,rows[(i+1)%len(rows)],[profile[i][2]]*steps)
 def spear(self,rows,side=1,vertical=False,sharp=False):
  # Stations along a carved fin: left shoulder / ridge / right shoulder, eased bevel, closed reverse.
  prev=None
  for u,lo,crest,hi,d,rel,t in rows:
   c1=lo+(crest-lo)*.12;c2=hi+(crest-hi)*.12
   def V(v,r):return self.v(v*side,u,r) if vertical else self.v(u*side,v,r)
   row=[V(lo,d),V(c1,d+.18*rel),V(crest-.042*(crest-lo),d+rel*.97),V(crest,d+rel),V(crest+.054*(hi-crest),d+.97*rel),V(c2,d+.18*rel),V(hi,d),V(hi-(hi-lo)*.037,d-t),V(lo+(hi-lo)*.037,d-t)]
   if vertical and self.names[-1]=='上冠中脊' and u in (47.3,49.3):
    for j in (2,3,4):
     x,yy,h=self.vs[row[j]]
     lift=.00485 if u==47.3 else .00412
     self.vs[row[j]]=(x,yy+1.31*lift,h+lift)
   if prev and vertical and self.names[-1]=='上冠中脊' and u>=49.3:
    self.link(prev,row,[3,7,3,4,1,3,7,2,3] if u==49.3 else [3,7,5,1,4,7,5,2,3],False)
   elif prev:
    self.link(prev,row,[3,7,6,1,4,0,5,2,3] if vertical else [3,7,6,1,1,4,5,2,3],not sharp)
   else:self.f(row,3,False)
   prev=row
  self.f(prev,2,False)
 def arch(self,old):
  # H0 PMX sub-island whose first vertex is 237. Include its tiny detached UV seam triangles.
  me=old.data
  nb=[set() for v in me.vertices]
  for e in me.edges:
   a,b=e.vertices;nb[a].add(b);nb[b].add(a)
  indices={};cc=[]
  for i in range(len(nb)):
   if i in indices:continue
   l=[i];indices[i]=len(cc);group=[i]
   while l:
    for n in nb[l.pop()]:
     if n in indices:continue
     indices[n]=len(cc);l.append(n);group.append(n)
   cc.append(group)
  assert len(cc[2])==326 and 237 in cc[2]
  which={2,25,26}
  positions={};uv=me.uv_layers['PMX_UV']
  for f in me.polygons:
   if indices[f.vertices[0]] not in which:continue
   face=[]
   for i in f.vertices:
    if i not in positions:
     positions[i]=len(self.vs);self.vs.append(tuple(me.vertices[i].co+Vector((0,-.004,0))))
    face.append(positions[i])
   self.f(face,0,f.use_smooth,[uv.data[i].uv[:]for i in f.loop_indices])
  self.original=positions
 def finish(self,old,prev):
  me=B.meshes.new('H2.1 / 银饰 · 嵌件与原始带环')
  me.from_pydata(self.vs,[],self.fs)
  mats=[old.data.materials[0],prev.data.materials[3],prev.data.materials[4],prev.data.materials[5]]
  for m in mats:me.materials.append(m)
  uv=me.uv_layers.new(name='PMX_UV')
  uv.data.foreach_set('uv',np.asarray(self.uv,'f').ravel())
  attr=me.attributes.new('H21_part','INT','FACE')
  attr.data.foreach_set('value',np.asarray(self.part,'i'))
  for f,j,s in zip(me.polygons,self.slots,self.smooth):f.material_index=j;f.use_smooth=s
  bm=bmesh.new();bm.from_mesh(me)
  bm.faces.ensure_lookup_table()
  # Preserve original arch normals and winding. All sculpted parts have a closed back.
  bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces if self.part[f.index]!=0])
  bm.to_mesh(me);bm.free();me.update()
  assert not me.validate(verbose=True)
  me['part_names']=' | '.join(self.names)
  me['H0_source']=list(self.original.keys());me['H0_copy']=list(self.original.values())
  return me
def build(old,prev):
 m=Metal()
 m.start('原版穿带环');m.arch(old)
 m.start('靛蓝衬底')
 m.band(52,39.5,[(0,1.9,9),(-1,2.9,9),(-5,3.35,9),(-19,3.6,9),(-24,3.55,9),(-27,2.45,11),(-27,.95,11),(-1,.65,11)],h=3,power=1.24)
 m.start('外圈双槽')
 rim=[(0,.7,3),(0,4.2,2),(-.38,5.15,1),(-1.17,5.83,5),(-3.15,6.59,0),(-6.58,7.09,6),(-7.22,7.04,2),(-7.58,6.07,11),(-8.05,6.01,2),(-8.45,7.01,4),(-9,7.36,0),(-11.7,7.14,4),(-12.77,6.67,1),(-13.31,5.97,2),(-13.42,1.55,3)]
 m.band(56.9,44.8,rim,h=3.15,power=1.28)
 # A low collar under the old arch. Its centre stays open.
 m.start('带环底座')
 m.band(23.5,18.9,[(0,2,3),(-1,4.6,11),(-7,5.6,11),(-14,5.8,11),(-18.65,5.5,11),(-18.65,1.9,11)],h=.65,steps=104)
 m.band(7.2,7.5,[(0,1.7,11),(0,5.7,11),(-7.11,5.7,11),(-7.11,1.8,11)],steps=64)
 m.band(25.7,21.2,[(0,3,3),(-.28,6.1,3),(-1.5,7.6,7),(-2.95,8.05,3),(-4.15,8.33,2),(-5.12,7.41,2),(-6,5.3,11),(-6.5,1.55,11)],h=1.8,steps=112)
 m.start('上冠中脊')
 m.spear([(11.75,-6.87,0,6.87,15.3,4.3,8.7),(18,-7.97,0,7.97,12.7,5.3,9.1),(26,-9.2,0,9.2,11.9,5.45,7.6),(33,-10.4,0,10.4,11.4,6.1,7.6),(38.6,-12.75,0,12.75,10.45,6.9,7.5),(41.5,-12.95,0,12.95,10.25,7,7.7),(47.3,-11.2,0,11.2,10.2,7.6,7.3),(49.3,-10.85,0,10.85,10.25,7.3,6.4),(55.9,-5.95,0,5.95,9.8,4.6,4.55),(64.4,-.072,0,.072,8.7,.15,.55)],vertical=True,sharp=False)
 for s in [-1,1]:
  m.start('星肩 '+str(s))
  m.spear([(5.7,34.3,40.65,48.3,8.8,5,4.6),(9.7,33.1,39.9,48.05,9.3,5.6,5.1),(12.2,34.9,40.7,47.55,9.7,5.9,5.3),(16,37.3,42.35,47.35,9.35,5.05,4.8),(21.5,40.5,44.7,47.45,9,3.3,4),(28.7,47.65,47.8,47.9,8.65,.15,1.25)],s,sharp=False)
  m.start('掠翼 '+str(s))
  m.spear([(28.6,3.1,3.45,3.7,7.3,.32,1.4),(31.9,2.4,4.8,6.75,7.8,2.15,3),(34.65,-6.14,5.5,9.2,7.9,3.8,4),(38,-5.3,7.3,11.85,8.5,4.91,5.5),(40.7,-3.56,8.2,12.6,8.85,5.5,6.8),(44,1.9,9.1,13,9.1,5.54,7.2),(48,2.6,10.07,17.5,9.25,5.65,7.3),(51.2,2.2,10.2,18.1,8.9,5.6,7.25),(54.3,2.15,10.7,16.75,8.2,5.25,6.7),(61.2,3.7,11.1,15.26,7.2,4.34,5.3),(68.36,7.75,11.85,14.35,6.65,2.65,4.2),(75.1,11.67,13.14,13.88,6,.9,2.45),(78.180495,13.8,13.9,14,5.95,.12,.7)],s)
  m.start('翼间短销 '+str(s))
  m.spear([(22.1,1.9,3.65,5.25,5.86,1,3),(25,2.42,3.6,4.78,6.1,1.16,3.4),(29,2.46,3.51,4.56,6.23,1.21,3.6),(33,2.15,3.87,5.3,6.08,1.13,2.87)],s)
  m.start('下耳 '+str(s))
  m.band(16.95,17.6,[(0,.38,2),(0,2.12,6),(-.83,3.55,1),(-2.31,4.51,0),(-6.73,5.54,6),(-8.5,4.93,4),(-9.04,3.65,3),(-9.04,.71,2)],x=44.7*s,h=-39.6,steps=80,power=.76,skew=-1.05*s)
  m.spear([(32.7,-63.05,-62.84,-62.62,2.55,.11,.4),(40.56,-61.8,-59.23,-54,2.95,1.49,2),(52,-59.23,-55.2,-49.7,3.52,2.4,2.8),(59,-57.8,-53,-47.55,4.02,1.86,2.89),(66.5,-53.2,-52.96,-52.8,3.45,.22,.85)],s,sharp=True)
 m.start('中脊刻线')
 m.spear([(12.3,-.16,0,.16,19.5,.24,1.8),(18,-.59,0,.59,18,.65,1.9),(26,-.76,0,.76,17.35,.76,1.9),(33,-.99,0,.99,17.5,.89,1.95),(38.6,-1.08,0,1.08,17.35,.98,2.1),(41.5,-1.09,0,1.09,17.25,.9,2),(47.3,-.76,0,.76,17.8,.8,2.2),(49.3,-.68,0,.68,17.55,.6,2),(55.9,-.41,0,.41,14.4,.5,2.2),(63.95,-.055,0,.055,9,.16,1.1)],vertical=True)
 m.start('鎏金小钩')
 rows=[]
 for i in range(25):
  t=i/24;a=pi*(1.135-.7*t);w=1.83*(1-t)**.86+.14
  x=63.45+13.8*cos(a);z=17.25+12.9*sin(a)
  row=[m.v(x+w*cos(j*pi/6)*cos(a),z+w*cos(j*pi/6)*sin(a),6.8+w*sin(j*pi/6))for j in range(12)]
  if rows:m.link(rows[-1],row,10)
  rows.append(row)
 m.f(rows[0],10);m.f(rows[-1],10)
 return m.finish(old,prev)
