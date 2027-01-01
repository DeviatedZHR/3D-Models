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

for n in ['0959','0960']: body12.knee(ob[n],ar)
import time
start=time.time()
print('Start sequence',flush=True)
series={}
for i in range(1,171):
    activate(sc,i)
    pt,ft,bt=mesh(o)
    s={}
    u=np.asarray(bt.overlap(bt),'i').reshape(-1,2);u=u[u[:,0]<u[:,1]]
    a,c=ft[u[:,0]],ft[u[:,1]]
    u=u[~(a[:,:,None]==c[:,None,:]).any((1,2))]
    if len(u):
        s['self']=len(u)
        r=p[np.unique(ft[u.ravel()])]
        print('Self',i,r.min(0).round(1),r.max(0).round(1),flush=True)
    for n in ('0938','0939','0940','0973','0959','0960','Dress'):
        pp,ff,bb=mesh(ob[n]);pairs=bt.overlap(bb)
        if pairs and (n!='0959' or len(pairs)>4):s[n]=len(pairs)
    if s:series[i]=s
    if i%20==0:print(i,time.time()-start,len(series),flush=True)
print(series)
Path("Temp/bodyResults.json").write_text(json.dumps(series),encoding='utf8')

