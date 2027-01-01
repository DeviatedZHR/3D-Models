"""V52.12. Shoulder panel reflow and pose-space strain relief.
Topology-safe constraint fitting: solve control directions from the edited rest graph.
Each key uses joint transforms alone. There is no timeline or cache dependency at playback.
"""
import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
names = ['0937','0938','0939','0940','0943','0974']
C=bpy.context
def frame(sc,f):
    sc.frame_set(f);C.view_layer.update()
def points(m):
    a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel())
    return a.astype(float)*1000.
def mesh(o):return o.evaluated_get(C.evaluated_depsgraph_get()).data
def remesh(o,n):
    m=o.data;old=points(m)
    bm=bmesh.new();bm.from_mesh(m)
    # Keep matching corner normals across new loops. Preserve sewing, UV and mark boundaries.
    def reserve(f):
        if n not in ('0938','0939'):return False
        return any(145<abs(v.co.x*1000)<216 and v.co.y<-.020 for v in f.verts)
    sel=[f for f in bm.faces if not reserve(f) and len(f.verts)==3 and (n!='0940' or min(v.co.z for v in f.verts)>1.)]
    before=len(bm.faces)
    bmesh.ops.join_triangles(bm,faces=sel,cmp_uvs=True,cmp_vcols=False,cmp_materials=True,cmp_seam=True,cmp_sharp=True,
        angle_face_threshold=.10 if n=='0937' else .22 if n!='0958' else .17,angle_shape_threshold=.85)
    bm.to_mesh(m);bm.free();m.update()
    assert np.max(abs(old-points(m)))<.001
    return [before,len(m.polygons),sum(len(f.vertices)==4 for f in m.polygons)]
def clamp(x):return np.clip(x,0,1)
def lengths(x):return np.linalg.norm(x,axis=-1)
def normalize(x):return x/np.maximum(lengths(x)[...,None],1e-7)
def spin(arm,o):
    m=o.data;bs=arm.pose.bones
    r=np.stack([np.array((b.matrix@b.bone.matrix_local.inverted()).to_3x3()) if (b:=bs.get(g.name)) and b.bone.use_deform else np.zeros((3,3)) for g in o.vertex_groups])
    v=np.zeros((len(m.vertices),3,3));ws=np.zeros(len(v))
    for p in m.vertices:
        for a in p.groups:
            if a.weight>0 and abs(r[a.group,0]).sum()>0:
                v[p.index]+=a.weight*r[a.group];ws[p.index]+=a.weight
    v[ws==0]=np.eye(3)
    return v/np.where(ws>0,ws,1)[:,None,None]
def fit(rest,pose,edges,kind,labels):
    # Coincident cut boundaries are solved together. They stay separate in mesh and UV.
    ident={};key=[]
    for p,q in zip(rest,pose):
        a=tuple(np.round(np.r_[p,q],2));key.append(ident.setdefault(a,len(ident)))
    key=np.array(key);l=len(ident)
    def down(x):
        out=np.zeros((l,3));out[key]=x;return out
    base=down(rest);target=down(pose);x=target.copy()
    flag=np.array(labels)[np.unique(key,return_index=True)[1]]
    xx,y,z=base.T;xx=abs(xx)
    p,q=np.unique(np.sort(key[edges],axis=1),axis=0).T
    lens=lengths(base[p]-base[q])
    lim=clamp((z-1001)/90)*clamp((xx-34)/44)*clamp((370-xx)/80)
    if kind=='bend':lim*=clamp((xx-145)/50)
    
    # Blue cuffs and cape edges should not move at rest.
    active=(lens>.08)&(lim[p]+lim[q]>0)
    p,q,lens=p[active],q[active],lens[active]
    stiffness=np.where(flag=='0937',.012,.0020)
    stiffness[flag=='0940']=.00055
    stiffness[flag=='0943']=.0025
    # Directional tensile budget: long facets share load, short edges stay flexible.
    bound=lens*1.38+.08
    deg=np.maximum(2,np.bincount(np.r_[p,q],minlength=l))
    def accum(v):return np.stack([np.bincount(p,g,minlength=l)-np.bincount(q,g,minlength=l)for g in v.T],axis=1)
    alpha=lim[:,None]/deg[:,None]
    cap=np.where(flag=='0937',10.,np.where(flag=='0940',69.,25.))*lim
    if kind=='bend':cap=np.minimum(10.,cap)
    for i in range(190):
        diff=x[p]-x[q];w=lengths(diff)
        f=(np.maximum(0.,w-bound)+np.minimum(0.,w-.72*lens)*.30)/np.maximum(.0001,w)
        dx=accum(diff*f[:,None])
        x-=alpha*dx*.85+(x-target)*stiffness[:,None]
        if i%4==3:
            d=x-target;x=target+d*np.minimum(1.,cap/np.maximum(1e-7,lengths(d)))[:,None]
    return (x-target)[key]
def bind(sc,arm,o,title,basis,delta,side,kind):
    if lengths(delta).max()<.08:return
    k=o.shape_key_add(name='V5212 · '+title+' '+side,from_mix=False)
    k.data.foreach_set('co',np.ascontiguousarray((basis+delta)*.001,dtype='f').ravel())
    d=k.driver_add('value').driver;d.type='SCRIPTED'
    for axis in 'YZ':
        for label,bone in [('s','UpperArm_1'),('e','Forearm_1'),('w','Wrist')]:
            var=d.variables.new();var.type='TRANSFORMS';var.name=label+axis
            a=var.targets[0];a.id=arm;a.bone_target='DEF-'+bone+'.'+side
            a.transform_type='LOC_'+axis;a.transform_space='WORLD_SPACE'
    sideway='min(1,max(0,(eZ-sZ+0.125)/0.123))'
    high='min(1,max(0,(eZ-sZ+0.002)/0.171))'
    reach='min(1,max(0,(sY-eY-0.040)/0.121))'
    d.expression={'raise':high+'*(1-'+reach+')','level':sideway+'*(1-'+high+')*(1-'+reach+')','cross':reach,'bend':'min(1,max(0,(wZ-eZ-0.027)/0.051))*min(1,max(0,(sZ-eZ-0.100)/0.075))'}[kind]
    o.data.shape_keys.update_tag();o.data.update()
def elbow(arm,ob,n,rest,pose,base):
    # The bent corner has to turn outside both skin lobes. Place the fold on
    # a shallow arc between the upper- and lower-arm tangents in bend space.
    side='L' if n=='0938' else 'R'
    sign=1 if side=='L' else -1
    h,e,w=[np.array(arm.pose.bones['DEF-'+b+'.'+side].head)*1000 for b in ('UpperArm_1','Forearm_1','Wrist')]
    u=normalize(h-e);v=normalize(w-e)
    ref=np.stack([normalize(v-u),normalize(v+u),sign*normalize(np.cross(u,v))])
    x,y,z=(rest*np.array([sign,1.,1.])-[247,10,1189]).T
    l=.66*x-.75*z;t=.75*x+.66*z
    a,b,c=(ref@(pose-e).T)
    def smooth(r):
        k=clamp(r);return k*k*(3-2*k)
    f=smooth((127-abs(l))/67)*smooth((52-abs(t))/34)*smooth((-13-y)/17)
    loc=np.stack([l*.136+2.,76.+.0049*l*l-.023*t*t,t*.97+1.],axis=1)
    return (e+loc@ref-base)*f[:,None]
def follow(o,arm):
    # Preserve the original two-contact orientation and metal rigidity. Roll the
    # hanger around the collar as the upper arm comes into horizontal adduction.
    g=bpy.data.node_groups.new('V5212 · 肩钩避袖','GeometryNodeTree')
    mod=o.modifiers.new(g.name,'NODES');mod.node_group=g
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    src=g.nodes.new('NodeGroupInput');out=g.nodes.new('NodeGroupOutput');sp=g.nodes.new('GeometryNodeSetPosition')
    src.location=(-280,0);out.location=(280,0)
    g.links.new(src.outputs[0],sp.inputs[0]);g.links.new(sp.outputs[0],out.inputs[0])
    for i,(tx,ty,tz) in enumerate(zip((.024,-.015,.014),(-.0008,-.001,0.),(-.002,-.004,0.))):
        dr=sp.inputs['Offset'].driver_add('default_value',i).driver;dr.type='SCRIPTED'
        for axis in 'YZ':
            for label,bone in [('s','UpperArm_1'),('e','Forearm_1')]:
                var=dr.variables.new();var.type='TRANSFORMS';var.name=label+axis
                a=var.targets[0];a.id=arm;a.bone_target='DEF-'+bone+'.R';a.transform_type='LOC_'+axis;a.transform_space='WORLD_SPACE'
        t0=(-.009,-.009,0)[i]
        dr.expression=f'{t0}*min(1,max(0,(sY-eY-.035)/.041))*min(1,max(0,(.160-sY+eY)/.031))+{tx}*min(1,max(0,(sY-eY-.085)/.073))+{ty}*min(1,max(0,(eZ-sZ-.115)/.051))+{tz}*min(1,max(0,(sY-eY-.01)/.025))*min(1,max(0,(.098-sY+eY)/.013))'
def close_gap(ob):
    # Rigid displacement from contact distance, common to every metal vertex.
    # Cap by other surfaces to avoid dragging one side through the sleeve.
    g=bpy.data.node_groups.new('V5212 · 肩钩近距随动','GeometryNodeTree')
    mod=ob['0958'].modifiers.new(g.name,'NODES');mod.node_group=g
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    depth={};rows={}
    def n(nd,inputs={},oi=0,**flags):
        v=g.nodes.new(nd);d=0
        for key,value in flags.items():setattr(v,key,value)
        for key,value in inputs.items():
            if isinstance(value,bpy.types.NodeSocket):
                g.links.new(value,v.inputs[key]);d=max(d,depth[value.node.name]+1)
            else:v.inputs[key].default_value=value
        i=rows.get(d,0);rows[d]=i+1
        v.location=(d*205,-i*330);depth[v.name]=d
        return v.outputs[oi] if v.outputs else None
    math=lambda op,a,b:n('ShaderNodeMath',{0:a,1:b},operation=op)
    pos=n('GeometryNodeInputPosition');metal=n('NodeGroupInput')
    surfaces=[n('GeometryNodeObjectInfo',{0:ob[key]},4,transform_space='RELATIVE') for key in ['0937','0939','0940','0954']]
    near=[n('GeometryNodeProximity',{0:ref,2:pos},0,target_element='FACES')for ref in surfaces]
    ds=[p.node.outputs[1] for p in near]
    dist=ds[0]
    for other in ds[1:]:dist=math('MINIMUM',dist,other)
    def minimum(d):return n('GeometryNodeAttributeStatistic',{0:metal,1:True,2:d},3,data_type='FLOAT',domain='POINT')
    gap=minimum(dist)
    select=math('LESS_THAN',ds[0],math('ADD',minimum(ds[0]),.0018))
    dv=n('ShaderNodeVectorMath',{0:near[0],1:pos},operation='SUBTRACT')
    avg=n('GeometryNodeAttributeStatistic',{0:metal,1:select,2:dv},0,data_type='FLOAT_VECTOR',domain='POINT')
    direction=n('ShaderNodeVectorMath',{0:avg},operation='NORMALIZE')
    shift=n('ShaderNodeVectorMath',{0:direction,3:math('MAXIMUM',0.,math('SUBTRACT',gap,.00175))},operation='SCALE')
    result=n('GeometryNodeSetPosition',{0:metal,3:shift})
    n('NodeGroupOutput',{0:result})
def apply(sc,ob):
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    frame(sc,0)
    report={'polygons':{n:remesh(ob[n],n)for n in names+['0958']}}
    frame(sc,0)
    offs={};edges=[];labels=[];total=0
    for n in names:
        o=ob[n];m=o.data;l=len(m.vertices);offs[n]=slice(total,total+l)
        e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
        edges.append(e+total);labels.extend([n]*l);total+=l
    edges=np.concatenate(edges)
    coord=lambda:np.concatenate([points(mesh(ob[n])) for n in names])
    rest=coord();pending=[]
    for kind,title,f in [('raise','外展上举',37),('level','肩高展臂',13),('cross','双肩前伸',150),('bend','肘窝松量',120)]:
        frame(sc,f);pose=coord()
        # The fitting set covers two elevations, horizontal adduction and elbow flexion.
        dp=fit(rest,pose,edges,kind,labels)
        report[kind]={}
        for n in names:
            if n=='0974':continue
            s=offs[n];o=ob[n];dx=dp[s]
            if lengths(dx).max()<.05:continue
            if kind=='bend' and n in ('0938','0939'):
                mods=[m for m in o.modifiers if m.type=='NODES' and m.show_viewport]
                for m in mods:m.show_viewport=False
                C.view_layer.update()
                raw=points(mesh(o))
                for m in mods:m.show_viewport=True
                C.view_layer.update()
                dx=elbow(arm,ob,n,rest[s],pose[s],raw)
            if n=='0937':dx*=.25
            if kind=='cross':
                dx*=.72
                # Keep anterior sleeve fullness over the humeral head.
                if n in ('0938','0939'):
                    x,y,z=rest[s].T
                    dx*=clamp((y+31)/27)[:,None]
            M=spin(arm,o)
            inv=np.linalg.inv(M.transpose((0,2,1))@M+np.eye(3)*.002)@M.transpose((0,2,1))
            delta=np.einsum('ijk,ik->ij',inv,dx)
            delta*=np.minimum(1.,95./np.maximum(lengths(delta),.0001))[:,None]
            report[kind][n]=float(lengths(delta).max())
            for side,sgn in [('L',1),('R',-1)]:
                a=(rest[s,0]*sgn>0)[:,None]
                pending.append((o,title,points(o.data),delta*a,side,kind))
    frame(sc,0)
    for p in pending:bind(sc,arm,*p)
    frame(sc,0)
    follow(ob['0958'],arm)
    close_gap(ob)
    frame(sc,0)
    return report
