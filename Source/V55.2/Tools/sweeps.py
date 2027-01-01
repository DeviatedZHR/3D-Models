"""New editable locks, swept over a small set of hand-shaped cubic guides in head space."""
def side_sweeps():
 import numpy as np
 from math import cos,sin,pi
 o=obj('0538')
 a=o.modifiers[0].object
 head=a.pose.bones['DEF-Head']
 M=(a.matrix_world@head.matrix@head.bone.matrix_local.inverted()@a.matrix_world.inverted()).inverted()
 mesh=bpy.data.meshes.new('552 · 耳后侧弧')
 new=bpy.data.objects.new('K2 / R1.Sweeps',mesh)
 o.users_collection[0].objects.link(new);new.parent=o.parent;new.matrix_parent_inverse=o.matrix_parent_inverse
 new.matrix_world=o.matrix_world;mesh.materials.append(o.data.materials[0])
 new['purpose']='552 · 侧后卷弧与卷梢。合并对象内独立发束，沿用原有鬓发骨链'
 new['id524']='R1.Sweeps'
 for g in o.vertex_groups:new.vertex_groups.new(name=g.name)
 skin=new.modifiers.new('Skin','ARMATURE');skin.object=a
 verts=[];faces=[];weights=[];tangent=[];depth=[];edge=[];lines=[];gleam=[]
 def lock(path,width,thick,tilt,side,brightness=.5,back=False):
  # Closed spindle with a lens section, flowing from the scalp into a pointed tip.
  k=16;rows=40;start=len(verts);C=np.asarray(path)
  for j in range(rows+1):
   t=j/rows;q=1-t
   pt=np.array([q**3,3*q*q*t,3*q*t*t,t**3])@C
   direction=3*np.array([q*q,2*q*t,t*t])@np.diff(C,axis=0)
   direction/=np.linalg.norm(direction)
   normal=np.array([tilt,1. if back else -1.,.02])
   U=np.cross(normal,direction);U/=np.linalg.norm(U);V=np.cross(direction,U)
   r=max(.008,(q**1.12)*(.14+3.76*t)**1.11)
   if back:
    u=min(1.,t/.58)
    r*=.045+.955*u*u*(3.-2.*u)
   # Interpolate between the same four deformation bones used by the adjacent side hair.
   h=pt[2];g=13 if side<0 else 7
   bands=[0,g,g+1,g+2];weight=[np.interp(h,[1410,1480,1535,1575,1620],b) for b in [[0.,.02,.34,.67,1.],[0,0,.26,.295,0],[0,.60,.4,.035,0],[1,.38,0,0,0]]]
   if back:
    g=25 if side<0 else 19
    bands=[0,g,g+1,g+2,g+3,g+4,g+5]
    main=np.interp(h,[1430,1490,1520,1580,1620],[.69,.42,.255,.35,.45])
    weight=[weight[0]]+[w*main for w in weight[1:]]+[w*(1-main) for w in weight[1:]]
   for i in range(k):
    phi=2*pi*i/k;cs=cos(phi);sn=sin(phi)
    p=pt+U*cs*width*r+V*sn*thick*r
    verts.append(tuple(M@Vector(p*.001)))
    weights.append(zip(bands,weight));tangent.append(direction.tolist())
    ridge=brightness+.14*sn+.124*cos(phi*4.0+.3*t)
    depth.append((ridge,.74+.165*sn,min(1.,max(0.,(h-1450)/147))))
    edge.append((max(0.,(abs(cs)-.88)/.12),.14+.35*(1.-sn)*.5,1.))
    lines.append((cs*width*r-.53*width*r,.62*max(0.,sn)*sin(pi*t),.37))
    gleam.append(((cs+.68)*width*r,0.74*max(0.,sn)*np.sin(pi*t)**.78,.92))
    if j>0:
     ix=start+(j-1)*k;u=ix+i;v=ix+(i+1)%k
     faces.append((u,v,v+k,u+k))
  faces.append(tuple(start+i for i in reversed(range(k))))
  faces.append(tuple(start+rows*k+i for i in range(k)))
 lock([[-92,5,1617],[-146,-4,1540],[-154,-25,1458],[-86,-28,1432]],13.8,3.4,-3.3,-1,.42)
 lock([[88,-10,1620],[135,-23,1556],[155,-26,1472],[89,-33,1430]],12.75,3.7,2.62,1,.45)
 lock([[-38,63,1655],[-91,121,1589],[-103,131,1468],[-49,90,1437]],16.3,3.4,-.96,-1,.39,True)
 lock([[41,61,1657],[93,111,1596],[106,153,1471],[49,98,1434]],15.7,3.35,.87,1,.43,True)
 mesh.from_pydata(verts,[],faces);mesh.update()
 for j,vg in enumerate(weights):
  for b,w in vg:
   if w>0:new.vertex_groups[b].add([j],w,'REPLACE')
 for p in mesh.polygons:p.use_smooth=True
 for nm,values in [('V32.Depth',depth),('V32.Edge',edge),('V32.Tangent',tangent),('F1.Silver.00',lines),('F1.Silver.14',gleam)]:
  data=mesh.attributes.new(name=nm,domain='POINT',type='FLOAT_VECTOR')
  data.data.foreach_set('vector',np.ascontiguousarray(values,np.float32).ravel())
 mesh.update();update()
 print('Swept temple and ear layers',len(verts),len(faces),flush=True)
side_sweeps()
