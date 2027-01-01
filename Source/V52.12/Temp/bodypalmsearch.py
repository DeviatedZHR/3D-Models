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
print(body12.apply(sc,ob))

o1=ob['0940'];x0=body12._base(o1);x,y,z=x0.T
sm=body12.smooth
w=sm((abs(x)-78.)/91.)*sm((-y-39.)/57.)*sm((1003.-z)/111.)
sarray=np.sign(x)
for sn,s in [('L',1),('R',-1)]:
    r=[]
    for i in range(157,166):
        activate(sc,i)
        tip=ar.pose.bones['DEF-Thigh_1.'+sn]
        bend=float(tip.matrix_basis.to_euler().x)
        gain=min(max((-bend-.86)/.48,0.),1.)
        dg=C.evaluated_depsgraph_get()
        p,f,b=mesh(o); q,g,c=mesh(o1)
        surf=[mesh(ob[n])[2] for n in ('Dress','0973','0953')]
        mask=w*(sarray*s>0.)
        use=((mask[g]>0).any(1))
        mp=np.zeros((len(x),3,3))
        trs={gr.index:np.array((ar.pose.bones[gr.name].matrix @ ar.pose.bones[gr.name].bone.matrix_local.inverted()).to_3x3()) for gr in o1.vertex_groups if ar.pose.bones.get(gr.name)}
        for vi in np.unique(g[use]):
            for group in o1.data.vertices[int(vi)].groups:
                if group.group in trs:mp[vi]+=group.weight*trs[group.group]
        mp*=mask[:,None,None]*gain
        mp[:,:,0]*=s
        used,sub=np.unique(g[use],return_inverse=True)
        r.append((q[used],sub.reshape(-1,3).tolist(),mp[used],b,surf))
    def score(a):
        ns=[]
        for q,sub,M,b,surf in r:
            qt=q+M@a
            bb=BVHTree.FromPolygons(qt.tolist(),sub,all_triangles=True)
            ns.append(len(bb.overlap(b)))
        return ns
    grid=[]
    for dx in range(0,-41,-4):
        for dy in range(-4,29,4):
            for dz in range(-12,25,4):
                a=(dx,dy,dz);l=np.linalg.norm(a)
                if l>40:continue
                cnt=score(a)
                grid.append((sum(cnt)*10+l,a,cnt))
    print(sn,sorted(grid)[:7],flush=True)
    for _,a,cnt in sorted(grid)[:4]:
        def compare(v):
            s=[]
            for q,sub,M,b,surf in r:
                qt=q+M@v
                bb=BVHTree.FromPolygons(qt.tolist(),sub,all_triangles=True)
                s.append([len(bb.overlap(o))for o in surf]+[len(bb.overlap(bb))])
            return np.asarray(s).sum(0)
        print(a,cnt,compare(a),compare((0.,0.,0.)))

