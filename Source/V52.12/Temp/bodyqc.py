import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd().parent/'V52.11/Tools'),str(Path.cwd()/'Tools')]
from core11 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='B3');activate(sc,0);ob=ids(sc);ar=rigof(sc)
o=ob['0972'];m=o.data
import body12
from mathutils.bvhtree import BVHTree
def mesh(o):
    dg=C.evaluated_depsgraph_get();m=o.evaluated_get(dg).data;m.calc_loop_triangles()
    p=body12._p(m.vertices);f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
    b=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    return p,f,b
def check(p,b,mask):
    dst=np.array([b.find_nearest(q)[3]for q in p])
    for n,c in mask.items():
        t=dst[c]
        if t.size: print(n,np.percentile(t,[50,90,95,99,100]).round(3),p[c][t.argmax()].round(1))
v0,f0,b0=mesh(o)
print(body12.apply(sc,ob));C.view_layer.update()
p,f,b=mesh(o)
def masks(p):
    x,y,z=p.T
    return dict(all=x>-900,hand=abs(x)>399,arm=(abs(x)>160)&(abs(x)<390),foot=z<90,leg=(z>90)&(z<880),trunk=(abs(x)<160)&(z>900))
check(v0,b,masks(v0)); check(p,b0,masks(p))
q=p[f]
q2=q.mean(1)
x,y,z=q2.T
for label,mask in [("hand",(abs(x)>410)&(z<1100)),("thigh",(abs(x)<170)&(z>=580)&(z<760)),("overall",x>-999)]:
    u=q[mask];area=np.linalg.norm(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]),axis=1)/2
    ed=np.sort(np.linalg.norm(u-np.roll(u,1,axis=1),axis=2),axis=1)
    sin=2*area/(ed[:,1]*ed[:,2])
    print(label,'area',len(u)*10000/area.sum(),'slim',100*np.mean(sin<np.sin(np.deg2rad(10))),'median',np.median(ed),'smallest',area.min())
activate(sc,160)
p1,f1,b1=mesh(o)
x1,f2,c=mesh(ob['0940'])
ii=np.unique(f1[np.array(b1.overlap(c))[:,0]])
for i in ii[::max(1,len(ii)//8)]:
    loc,norm,idx,dist=c.find_nearest(p1[i])
    print('COAT',p[i].round(1),p1[i].round(1),np.round(loc[:],1),np.round(norm[:],2),round(dist,2),[(o.vertex_groups[g.group].name,round(g.weight,1)) for g in o.data.vertices[int(i)].groups])
for bone in ar.pose.bones:
    if bone.name in ['DEF-Wrist.L','DEF-Forearm_2.L','DEF-Finger_Index1.L']:
        print(bone.name,np.round((bone.matrix @ bone.bone.matrix_local.inverted()).to_3x3(),3),np.round(bone.matrix_basis.to_euler()[:],3))

