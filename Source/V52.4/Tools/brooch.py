"""Brooch construction. Local X left/right, h above the ribbon socket, d front relief. Dimensions in mm."""
from rig import *
import bmesh
from materials import plating
from math import sin,cos,pi
class Mount:
 def __init__(self):
  self.xyz=[];self.face=[];self.slots=[];self.smooth=[];self.groups={}
 def v(self,x,h,r):
  depth=132.65-.47*h-.00092*x*x+r
  idx=len(self.xyz);self.xyz.append((x*.001,-depth*.001,(1317+h)*.001))
  return idx
 def f(self,indices,mat=0,smooth=False):
  self.face.append(indices);self.slots.append(mat);self.smooth.append(smooth)
 def band(self,rx,rz,profile,x=0,h=0,steps=96,smooth=True):
  # Sequence of normal offsets and depth makes a closed annulus with a bevel and contrasting faces.
  circles=[]
  for dr,rel,mat in profile:
   circles.append([self.v(x+(rx+dr)*cos(i*2*pi/steps),h+(rz+dr)*sin(i*2*pi/steps),rel)for i in range(steps)])
  for i,l in enumerate(circles):
   k=circles[(i+1)%len(circles)]
   for j in range(steps):self.f([l[j-1],l[j],k[j],k[j-1]],profile[i][2],smooth)
 def blade(self,points,peaks,topology,base,lip=.88,accent=1):
  # Topology triangulates the ridges. The reverse side has the same perimeter and flat back.
  n=len(points);mid=np.array([(p[0],p[1])for p in points]).mean(0)
  surface=[self.v(*p)for p in points+peaks]
  outline=[self.v(*((np.array([x,z])-mid)*.956+mid),v+lip)for x,z,v in points]+surface[n:]
  back=[self.v(x,z,base)for x,z,v in points]
  for i in range(n):
   self.f([surface[i-1],surface[i],outline[i],outline[(i-1)%n]],accent if i%3 else 6)
   self.f([back[i-1],back[i],surface[i],surface[i-1]],2)
  self.f(back,5)
  for mat,idx in topology:self.f([outline[i]for i in idx],mat)
 def sickle(self,profile):
  frames=[]
  for x,z,w,a,d in profile:
   row=[self.v(x+w*u*cos(a),z+w*u*sin(a),d+v*w) for u,v in [(1,0),(.68,.5),(-.22,.79),(-.91,.28),(-1,0),(-.61,-.31),(.7,-.37)]]
   if frames:
    l=frames[-1]
    for j in range(7):self.f([l[j-1],l[j],row[j],row[j-1]],[2,6,4,1,4,5,2][j],True)
   frames.append(row)
  self.f(frames[0],2);self.f(frames[-1],4)
 def finish(self,name):
  me=B.meshes.new(name);me.from_pydata(self.xyz,[],self.face)
  for j in range(7):me.materials.append(plating(j))
  for f,idx,s in zip(me.polygons,self.slots,self.smooth):f.material_index=idx;f.use_smooth=s
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
  assert not me.validate(verbose=True)
  return me
def brooch(i):
 m=Mount()
 rx,rz,ww,tip,flare,wx,real,high=[None,(53,41,14,60,29,5.25,9,0),(48.5,43,12,70,22.5,10.5,14,3.7),(51.5,42,12.5,65,25.8,7.6,11.8,1.15)][i]
 # Sapphire support plate and main silver rim. The three profiles share a fixed socket.
 m.band(rx-3,rz-3,[(0,.7,5),(0,3,3),(-5,4,3),(-11,3.6,3),(-19,2,3),(-22,2.3,3),(-24,1,5),(-24,.45,5)])
 rim=[(0,0,2),(0,4,6),(-1,5.6,1),(-2,6.1,0),(-ww+2.2,7.1,6),(-ww+.9,6.7,1),(-ww,5.2,2),(-ww,.55,5)]
 if i==2:
  rim=[(0,.2,5),(0,4.7,6),(-1,6,1),(-2,6.6,0),(-5.1,8,2),(-5.75,7.75,5),(-6.3,7.32,6),(-7.1,8,0),(-ww+1.5,6.9,1),(-ww,5.8,2),(-ww,.7,5)]
 if i==3:
  rim=[(0,.2,5),(0,4,6),(-1.15,5.6,1),(-2.45,6.25,0),(-8,7.1,6),(-10.1,6.3,5),(-10.75,5.9,1),(-11.5,6.1,0),(-ww,4.85,2),(-ww,.7,5)]
 m.band(rx,rz,rim,smooth=(i!=2))
 # Pinched star finial. Each side is raised off the triangular central spine.
 w=flare;z=tip
 edges=[(0,z,real-2),(w*.41,z-11,real-2),(w,z-9.4,real-3),(w*.44,z-23,real-2),(5.8,16.5,real-.3),(-5.8,16.5,real-.3),(-w*.44,z-23,real-2),(-w,z-9.4,real-3),(-w*.41,z-11,real-2)]
 ridges=[(0,z-20,real+8),(0,16.9,real+4),(.31*w,z-16,real+.9),(-.31*w,z-16,real+.9),(0,z-7,real+3.5)]
 m.blade(edges,ridges,[(1,[0,1,13]),(6,[0,13,8]),(0,[13,1,11,9]),(2,[13,9,12,8]),(2,[1,2,11]),(0,[11,2,3]),(2,[11,3,4]),(0,[11,4,10,9]),(6,[9,10,5,12]),(0,[12,5,6]),(1,[12,6,7]),(0,[7,8,12]),(2,[4,5,10])],3,1.12,6)
 for s in [-1,1]:
  # Both extreme tips are locked to the source main component.
  top=wx;lift=high
  wing=[(s*x,h,d) for x,h,d in [(27,2,8),(40,top+1,8.5),(55,top*.72+lift,8.1),(78.180495,top+lift*2,6.6),(55,-.35+lift,8),(44,-top*.63,8),(39,0,9)]]
  ridges=[(s*42,2.8,12.8+high),(s*53,top*.58,11.3)]
  m.blade(wing,ridges,[(1,[0,1,7]),(0,[1,2,8,7]),(6,[2,3,8]),(0,[8,3,4]),(6,[8,4,5,7]),(2,[7,5,6]),(0,[6,0,7])],4)
  # Open hanging loops, sculpted tip.
  m.band(13.8,14.5,[(0,-2.6,2),(0,-.75,6),(-1.8,1.6,0),(-4.8,2.15,1),(-6.6,.45,2),(-6.6,-2.8,5)],x=34.6*s,h=-41.2,steps=56)
  pts=[(s*x,z,r)for x,z,r in [(34,-51,2.2),(44,-48,1.7),(54,-53,1.75),(39,-55,1.9),(29,-58,1.9)]]
  m.blade(pts,[(40*s,-52,4)],[(0,[0,1,5]),(1,[1,2,5]),(6,[2,3,5]),(2,[3,4,5]),(0,[4,0,5])],-.7)
 if i!=1:
  # Shallow fluted silver ridge on the long finial.
  m.blade([(0,z-5,real+2),(.92,z-20,real+7.6),(.45,19,real+4),(0,17.85,real+4),(-.45,19,real+4),(-.92,z-20,real+7.6)],[(0,z-21,real+9.4)],[(1,[0,1,6]),(1,[1,2,3,6]),(6,[3,4,5,6]),(0,[5,0,6])],real-.5,.35,6)
 # Small single crescent on viewer right.
 m.sickle([(53,4,3.1,.28,5.4),(51,9,2.95,0,6.3),(51.7,14.6,2.48,-.4,6.4),(55,19,1.95,-.79,6.6),(60,21,1.27,-1.32,6.4),(65,21.3,.72,-1.7,6),(69,20,.09,-1.9,5.5)])
 # Concentric socket leaves the cloth exit open.
 m.band(25.3,22.8,[(0,2,2),(0,9.3,0),(-1.65,11.6,1),(-3.3,12.2,6),(-5,11.6,3),(-7,11.8,5),(-8.4,10.7,2),(-8.4,1,5)])
 m.band(20.1,18.7,[(0,9,2),(0,13.9,0),(-1.25,15.55,1),(-3.5,16.3,0),(-5.9,15.2,2),(-6.7,14.2,5),(-6.7,2.3,5)])
 m.band(15.5,14.3,[(0,1,5),(0,4,5),(-15.45,4,5),(-15.45,1,5)])
 # Recessed spindle ties the dark insert to the pointed tongue.
 m.band(4.0,3.2,[(0,3.2,5),(0,18,2),(-3.94,18.1,2),(-3.94,3.2,5)],h=2.4,steps=32)
 # Small downward tongue on the central socket.
 m.blade([(-3.4,4,21),(3.4,4,21),(3.25,-9,22),(0,-13.5,24),(-3.25,-9,22)],[(0,-6,25)],[(2,[0,1,5]),(6,[1,2,5]),(0,[2,3,5]),(6,[3,4,5]),(0,[4,0,5])],16.8)
 return m.finish('H%d · 星冠 / 银环 / 穿带座'%i)
