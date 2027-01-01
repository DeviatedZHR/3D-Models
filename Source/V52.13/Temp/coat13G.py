"""V52.13: double-sided coat panels. Keep stitch IDs, corner attributes and rest pattern."""
import bpy,bmesh,numpy as np
from sleeve12 import frame,mesh,points,spin,lengths,bind
from body12 import _set,_base
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3.-2.*t)
def patch(p,seams,c,r,scale=.9,end=.55,count=12):
 d=(p-c)/r;h=np.linalg.norm(d,axis=1)
 # sample basis vectors by farthest point among vertices inside support ellipsoid
 ix=[int(np.argmin(h))];dis=np.full(len(p),np.inf)
 for _ in range(count-1):
  dis=np.minimum(dis,np.linalg.norm(d-d[ix[-1]],axis=1))
  ix.append(int((dis*(h<scale)).argmax()))
 V=np.c_[np.ones(len(p)),d]
 w=V@np.linalg.pinv(V[ix])
 a=smooth((1.-h)/(1.-end))
 a[seams]=0
 return np.array(ix),w,a

def follow(ob,arm):
    # Fit small linear supports over each densely folded underarm. At run time
    # reconstruct only the non-affine residual of the current skinned surface.
    o=ob['0940'];p=points(mesh(o));m=o.data
    adj=np.vstack([points(mesh(ob[k])) for k in ('0943','0974')])
    seams=np.flatnonzero(np.any(np.linalg.norm(p[:,None]-adj[None,:],axis=2)<.01,axis=1))
    count=12;I=np.zeros((len(p),count),dtype='i');W=np.zeros(I.shape,'f')
    for sg in (-1,1):
        ix,w,a=patch(p,seams,[sg*133.,1.,1233.],np.array([68.,49.,70.])*.83,.7,.49,count)
        inside=a>0
        I[inside]=ix;W[inside]=w[inside]*(a[inside,None]*.79)
    g=bpy.data.node_groups.new('V5213 · 侧缝褶皱过渡','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(t,x,y,**kw):
        a=g.nodes.new(t);a.location=(x,y)
        for k,v in kw.items():setattr(a,k,v)
        return a
    link=g.links.new
    src=node('NodeGroupInput',0,260).outputs[0]
    pos=node('GeometryNodeInputPosition',0,0).outputs[0]
    def attr(n,typ,a,x,y):
        m.attributes.new(n,typ,'POINT').data.foreach_set('value',np.ascontiguousarray(a))
        v=node('GeometryNodeInputNamedAttribute',x,y,data_type=typ)
        v.inputs[0].default_value=n
        return v.outputs[0]
    def op(k,a,b,x,y):
        n=node('ShaderNodeVectorMath',x,y,operation=k)
        link(a,n.inputs[0]);link(b,n.inputs[3 if k=='SCALE'else 1])
        return n.outputs[0]
    slots=[]
    for j in range(count):
        y=-340*j
        idx=attr('v5213_src'+str(j),'INT',I[:,j],240,y)
        weight=attr('v5213_w'+str(j),'FLOAT',W[:,j],650,y-86)
        f=node('GeometryNodeSampleIndex',440,y,data_type='FLOAT_VECTOR',domain='POINT')
        link(src,f.inputs['Geometry']);link(idx,f.inputs['Index']);link(pos,f.inputs['Value'])
        diff=op('SUBTRACT',f.outputs[0],pos,650,y+110)
        slots.append(op('SCALE',diff,weight,870,y))
    x=1080;dy=-340
    while len(slots)>1:
        slots=[op('ADD',slots[i],slots[i+1],x,dy*i) if i+1<len(slots) else slots[i] for i in range(0,len(slots),2)]
        x+=200;dy*=2
    sp=node('GeometryNodeSetPosition',x,240);link(src,sp.inputs[0]);link(slots[0],sp.inputs['Offset'])
    out=node('NodeGroupOutput',x+230,240);link(sp.outputs[0],out.inputs[0])
    mod=o.modifiers.new(g.name,'NODES');mod.node_group=g
    return dict(affected=int((W!=0).any(1).sum()),stitches=len(seams),anchors=count)
def diagonal(o):
    # Keep opposing inner / outer triangle diagonals parallel even at maximum flexion.
    m=o.data;bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
    loops=[(597,591),(2009,2004),(2379,2382)]
    for i,j in loops:
        face=next(f for f in bm.verts[i].link_faces if bm.verts[j] in f.verts)
        a,b=[v for v in face.verts if v not in (bm.verts[i],bm.verts[j])]
        bmesh.utils.face_split(face,a,b)
    bm.to_mesh(m);bm.free();m.update()
    return loops
def fit(sc,ob,arm):
    o=ob['0940'];p=_base(o);x,y,z=p.T
    seams=points(mesh(ob['0943']))
    q=points(mesh(o))
    lim=np.linalg.norm(q[:,None]-seams[None,:],axis=2).min(1)>.01
    for side,sg in [('L',1),('R',-1)]:
        w=smooth((sg*x-95)/21)*smooth((-y-43.)/26.)*smooth((z-1250)/39.)*lim
        delta=w[:,None]*np.array([5.2*sg,-1.2,-2.])
        if side=='L':
            delta[289,1]+=2.0;delta[293,1]+=.85
        bind(sc,arm,o,'前伸侧领余量',p,delta,side,'cross')
    w=smooth((x-117.)/69.)*np.exp(-((z-987.)/82.)**2)
    d=w[:,None]*np.array([-7.,0.,0.])
    _set(o,arm,'侧摆避袖 L','DEF-Thigh_1.R',p,d,'min(1,max(0,(bend-.005)/.058))')
    o=ob['0953'];p=_base(o);x,y,z=p.T
    w=smooth((z-1150.)/38.)*smooth((x+85.)/35.)
    d=w[:,None]*np.array([-4.,-1.,-2.])
    d[:,0]-=1.4
    _set(o,arm,'前链松量','DEF-Thigh_1.L',p,d,'min(1,max(0,(-bend-.26)/.23))*min(1,max(0,(1.1+bend)/.21))')
def strain(sc,ob,arm):
    o=ob['0940'];p=_base(o)
    frame(sc,1);u=points(mesh(o));frame(sc,160);m=mesh(o);v=points(m)
    x,y,z=p.T
    lim=smooth((1040-z)/84.)*smooth((abs(x)-129)/59.)
    r=np.zeros_like(p)
    r[:,1]=-lim*.135*smooth((y+130.)/98.)*np.clip(v[:,1]-26.,-77.,105.)
    M=spin(arm,o);mt=M.transpose((0,2,1));inv=np.linalg.inv(mt@M+np.eye(3)*.002)@mt
    delta=np.einsum('ijk,ik->ij',inv,r)
    frame(sc,0)
    for side,sg in [('L',1),('R',-1)]:
        _set(o,arm,'蓝外裙侧摆松量 '+side,'DEF-Thigh_1.'+side,p,delta*(x*sg>0)[:,None],'min(1,max(0,(-bend-.60)/.91))')
    frame(sc,0)
    return float(lengths(delta).max())
def raise_relief(sc,ob,arm):
    o=ob['0940'];p=_base(o)
    frame(sc,0);u=points(mesh(o));adj=np.vstack([points(mesh(ob[k])) for k in ('0943','0974')])
    seams=np.flatnonzero(np.any(np.linalg.norm(u[:,None]-adj[None,:],axis=2)<.01,axis=1))
    frame(sc,1);ref=points(mesh(o));frame(sc,37);m=mesh(o);v=points(m)
    m.calc_loop_triangles();q=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',q.ravel())
    a,b=np.unique(np.sort(np.concatenate([q[:,mask]for mask in [(0,1),(1,2),(2,0)]]),axis=1),axis=0).T
    x,y,z=p.T
    lim=smooth((z-1040.)/115.)*smooth((abs(x)-40)/50.)*smooth((y+103.)/25.)*smooth((1310.-z)/35.)
    lim[seams]=0.
    keep=lim[a]+lim[b]>0
    a,b=a[keep],b[keep]
    L=lengths(ref[a]-ref[b])
    w=v.copy()
    scale=.89*lim[:,None]/np.maximum(2,np.bincount(np.r_[a,b],minlength=len(p)))[:,None]
    for _ in range(100):
        diff=w[a]-w[b];d=lengths(diff)
        r=diff*(np.maximum(0.,d-1.595*L)/np.maximum(.01,d))[:,None]
        w-=scale*np.stack([np.bincount(a,g,minlength=len(p))-np.bincount(b,g,minlength=len(p))for g in r.T],axis=1)+(w-v)*.005
    M=spin(arm,o);mt=M.transpose((0,2,1));inv=np.linalg.inv(mt@M+np.eye(3)*.002)@mt
    delta=np.einsum('ijk,ik->ij',inv,w-v)
    frame(sc,0)
    for side,sg in [('L',1),('R',-1)]:
        bind(sc,arm,o,'抬臂侧摆余量',p,delta*(x*sg>0)[:,None],side,'raise')
        d=o.data.shape_keys.animation_data.drivers[-1].driver
        for label,bone in [('s2','UpperArm_1'),('e2','Forearm_1')]:
            var=d.variables.new();var.type='TRANSFORMS';var.name=label
            a=var.targets[0];a.id=arm;a.bone_target='DEF-'+bone+'.'+('R' if side=='L' else 'L')
            a.transform_type='LOC_Z';a.transform_space='WORLD_SPACE'
        d.expression+='*min(1,max(0,(e2-s2-.020)/.112))'
    frame(sc,0)
    return float(lengths(delta).max())
def apply(sc,ob):
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    frame(sc,0);flips=diagonal(ob['0940']);frame(sc,0)
    fit(sc,ob,arm);frame(sc,0)
    support=follow(ob,arm);frame(sc,0)
    relax=strain(sc,ob,arm)
    relief=raise_relief(sc,ob,arm)
    return dict(raise_relief_mm=relief,diagonal=flips,support=support,relax_mm=relax)

