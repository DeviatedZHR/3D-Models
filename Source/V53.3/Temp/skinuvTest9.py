import bpy,numpy as np,sys,os
from pathlib import Path
sys.path.insert(0,str(Path('Tools').resolve()))
sys.dont_write_bytecode=True
bpy.ops.wm.open_mainfile(filepath=str(Path('Temp/all3.blend').resolve()))
sc=next(x for x in bpy.data.scenes if x.get('trial')=='S1')
bpy.context.window.scene=sc;sc.frame_set(0)
o=next(x for x in sc.objects if x.name.endswith(' / 0972'))
bpy.context.view_layer.objects.active=o
o.select_set(True)
"""V54 body UV. Non-destructive construction on a disposable coordinate and topology copy."""
import bpy
import numpy as np
from collections import defaultdict,Counter
from heapq import heappop,heappush

def unit(q):return q/np.maximum(1.e-16,np.linalg.norm(q,axis=-1,keepdims=True))
def cuts(m):
    # All chart rules refer to the stored rest shape, with units converted to mm.
    p=np.array([v.co[:] for v in m.vertices])*1000.
    f=np.array([a.center[:] for a in m.polygons])*1000.
    n=np.array([a.normal[:] for a in m.polygons])
    e=np.array([a.vertices[:] for a in m.edges],int)
    side=np.where(f[:,0]<0,1,0)
    sg=1-2*side
    x,y,z=abs(f[:,0]),f[:,1],f[:,2]
    axis=unit(np.array([.678,0.,-.735]))
    t=(x-108)*axis[0]+(z-1340)*axis[2]
    nb=[[] for _ in f]; ef=[[]for _ in e]
    for face in m.polygons:
        for i in face.loop_indices:ef[m.loops[i].edge_index].append(face.index)
    assert all(len(v)==2 for v in ef),'Expected a closed skin mesh'
    ef=np.array(ef)
    for a,b in ef:nb[a].append(b);nb[b].append(a)
    nm=n.copy()
    for _ in range(2):
        avg=np.zeros_like(n);np.add.at(avg,ef[:,0],nm[ef[:,1]]);np.add.at(avg,ef[:,1],nm[ef[:,0]])
        nm=unit(avg+2.5*nm)
    # Front and back trunk, closed neck cap, two limb cylinders per side.
    lab=np.where(nm[:,1]<0,1,2)
    lab[z>1484.99]=3
    leg=(z<852)
    lab[leg]=10+side[leg]
    arm=(t>96)&(x>134)&((z>1080)|(x>215))
    lab[arm]=20+side[arm]
    foot=z<136
    bottom=nm[:,2]<-.25
    lab[foot]=30+side[foot]*2+bottom[foot].astype(int)
    hand=arm & (t>445)
    palm=nm[:,0]*sg*.916+nm[:,2]*.4
    thumb=(y<-22)&(z<982)
    palm[thumb]=.63*nm[thumb,0]*sg[thumb]-.76*nm[thumb,1]+.17*nm[thumb,2]
    lab[hand]=40+side[hand]*2+(palm[hand]>0).astype(int)
    # Stagger two natural knuckle creases on each palm and its dorsal side.
    h=.408*(x-412.7)-.913*(z-1008.6)
    index=(y<-6.)&(y>-25.)
    middle=(y>=-6.)&(y<10.+np.maximum(h-96.,0.)*.20)
    ring=(y>=10.+np.maximum(h-96.,0.)*.20)&(y<24.+np.maximum(h-76.,0.)*.16)
    small=y>=24.+np.maximum(h-76.,0.)*.16
    finger=hand&(h>=69.)
    for j,which in enumerate((index,ring)):
        mask=finger&which
        lab[mask]+=4+4*j
    # Remove tiny detached patches arising from face normals near knuckles and skin folds.
    for rep in range(3):
        todo=set(range(len(f)))
        while todo:
            root=todo.pop();ids=[root]
            for a in ids:
                for b in nb[a]:
                    if b in todo and lab[b]==lab[root]:
                        todo.remove(b);ids.append(b)
            if len(ids)<18:
                count=Counter(lab[b] for a in ids for b in nb[a] if lab[b]!=lab[a])
                if count:lab[ids]=count.most_common(1)[0][0]
    seam=lab[ef[:,0]]!=lab[ef[:,1]]
    edge_len=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
    mid=.5*(p[e[:,0]]+p[e[:,1]])
    for k,start,end in [(10,30,1),(11,32,1),(20,40,1),(21,42,1)]:
        # Join the two cuff loops with a geodesic tucked toward the body.
        a=(lab[ef[:,0]]==k)|(lab[ef[:,1]]==k)
        bottom=np.isin(lab[ef],[start,start+1]).any(1)
        top=np.isin(lab[ef],[1,2]).any(1)
        src=set(e[a&bottom].ravel());dst=set(e[a&top].ravel())
        if k>=20:
            penalty=np.abs(mid[:,1]-11)/14+np.maximum(0,(abs(mid[:,0])-108)*.735+(mid[:,2]-1340)*.678+5)/7
        else:
            penalty=np.abs(mid[:,1]-9)/22+np.maximum(0,abs(mid[:,0])-65.)/12
        price=edge_len*(1.+.76*penalty**2)
        adj=defaultdict(list)
        for j in np.flatnonzero(a&~seam):
            l,r=e[j];adj[l].append((r,j));adj[r].append((l,j))
        todo=[(0,int(v)) for v in sorted(src)]
        dist={v:0 for v in src};prev={}
        while todo:
            s,v=heappop(todo)
            if s>dist[v]:continue
            if v in dst:break
            for b,j in adj[v]:
                alt=s+price[j]
                if alt<dist.get(b,1.e30):
                    dist[b]=alt;prev[b]=(v,j);heappush(todo,(alt,b))
        assert v in dst
        while v not in src:
            v,j=prev[v];seam[j]=True
    return seam,lab,ef
def run(m,method='ANGLE_BASED'):
    seam,lab,ef=cuts(m)
    m.edges.foreach_set('use_seam',seam)
    m.uv_layers.new(name='Skin54')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method=method,correct_aspect=False,margin_method='SCALED',margin=.001,no_flip=True,iterations=18)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(shape_method='CONCAVE',margin_method='ADD',margin=.0021,rotate_method='CARDINAL')
    bpy.ops.object.mode_set(mode='OBJECT')
    return lab,ef,seam

m=o.data;m.update();lab,ef,seam=run(m,'ANGLE_BASED');uv=np.array([l.uv[:]for l in m.uv_layers.active.data]);m.calc_loop_triangles();tri=np.array([a.loops[:] for a in m.loop_triangles]);face=np.array([a.polygon_index for a in m.loop_triangles]);v=np.array([m.vertices[m.loops[a].vertex_index].co[:]for a in range(len(m.loops))])*1000.;print('uv',uv.min(0),uv.max(0));np.savez('Temp/skinuvTest9.npz',lab=lab,ef=ef,seam=seam,uv=uv,t=tri,q=v,face=face)

