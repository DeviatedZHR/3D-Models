from pathlib import Path
import sys
R11=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R11/'Tools'),str(R11.parent/'V53.10/Tools')]
from base5310 import *
U11=R11/'Temp';A11=R11/'Audit'

sc,oo,src=begin(p10,'X1')
import shoulderDebug as sh
sh.apply(sc,oo,src)
from studio535 import rr
from mathutils import Vector
rr.local['studio535']=(-35,25,0,0,1360,455)
activate(sc,37);rr.camera(sc,'studio535');C.view_layer.update()
dg=C.evaluated_depsgraph_get()
v,f=geom(oo['0972'],dg);g=tree(v,f)
cam=sc.camera;mat=cam.matrix_world
for x,y in [(551,220),(556,215),(561,211),(567,205)]:
 z=mat@Vector(((x-371)*.455/742,(240-y)*.455/742,0));d=mat.to_3x3()@Vector((0,0,-1))
 ok,pos,normal,idx,hob,m=sc.ray_cast(dg,z,d)
 q,n,i,_=g.ray_cast(z*1000,d)
 print(hob.name,idx,pos,q,i)
 if i:print(v[f[i]])
activate(sc,171);v,f=geom(oo['0972'],C.evaluated_depsgraph_get());print(v[f[i]])

