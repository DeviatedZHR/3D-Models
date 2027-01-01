exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'probe2.py'),encoding='utf-8-sig').read().split("if (v/")[0].replace("draft.blend","master.blend"))
from mathutils import Euler
from math import radians as d
from collections import Counter
s.frame_set(149)
objs=[s.objects['手掌与前臂.'+k] for k in 'LR']
dg=bpy.context.evaluated_depsgraph_get()
data={}
def test(o,plot=False):
 e=o.evaluated_get(dg);mesh=e.data
 if o.name not in data:
  f=[a.vertices[:]for a in mesh.loop_triangles]
  gs=[max(v.groups,key=lambda g:g.weight).group if v.groups else 0 for v in mesh.vertices]
  names=[g.name.removeprefix('DEF-Finger_').split('.')[0] for g in o.vertex_groups]
  labels=[names[gs[q[0]]] for q in f]
  data[o.name]=(f,[set(i) for i in f],labels)
 f,fs,labels=data[o.name]
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 tree=BVHTree.FromPolygons(pp.tolist(),f,all_triangles=True)
 pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and fs[a].isdisjoint(fs[b])]
 return [len(pairs),Counter(tuple(sorted((labels[a],labels[b]))) for a,b in pairs).most_common(8)]if plot else len(pairs)
def pose(a,b,c,u=1,dz=(0,0,0,0),m=1,thumb=(10,21,19,7,20)):
 for side,h in [('L',1),('R',-1)]:
  def move(n,x,z=0):
   R.pose.bones['FK-Finger_'+n+'.'+side].rotation_quaternion=Euler((d(x),0,d(z*h)),'XYZ').to_quaternion()
  for j,digit in enumerate(['Index','Middle','Ring','Pinky']):
   for i,amt in enumerate((a+j*2*m,b-j*m,c+j*2*m),1):
    move(digit+str(i),amt,dz[j]if i==1 else 0)
  x,y,z,w,t=thumb
  move('Thumb1',u*x,u*y);move('Thumb2',u*z,u*w);move('Thumb3',u*t)
 bpy.context.view_layer.update()
def report(*args):
 pose(*args)
 print(args,test(objs[0],True),flush=True)
print('Base',test(objs[0],True),test(objs[1]),flush=True)
if __name__=='__main__':
 for q in [(71,87,53),(65,83,48),(60,80,43),(55,78,40),(50,78,40),(58,78,44,.7),(50,76,40,.6),(55,76,48,.5),(46,70,40,.5),(40,64,36,.6)]:report(*q)

