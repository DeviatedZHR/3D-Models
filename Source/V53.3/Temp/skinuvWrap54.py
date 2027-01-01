import bpy,numpy as np,sys,os
from pathlib import Path
sys.path.insert(0,str(Path('Tools').resolve()))
sys.dont_write_bytecode=True
bpy.ops.wm.open_mainfile(filepath=str(Path('Temp/all5.blend').resolve()))
sc=next(x for x in bpy.data.scenes if x.get('trial')=='S1')
bpy.context.window.scene=sc;sc.frame_set(0)
o=next(x for x in sc.objects if x.name.endswith(' / 0972'))
bpy.context.view_layer.objects.active=o
o.select_set(True)

"""Surface-fitted cloth repeats. Does not change existing UV sets or mesh seam flags."""
import numpy as np

UV = 'Weave54'
PERIOD = 32.0
def norm(v):
    return np.linalg.norm(v,axis=-1)
def unit(v):
    return v / np.maximum(norm(v)[...,None],1.e-16)
def cross(u,v):
    return u[...,0]*v[...,1]-u[...,1]*v[...,0]
def pct(a):
    return np.percentile(a,[5,50,95]).tolist()
def wpct(x,w):
    i=np.argsort(x)
    return np.interp(np.array([.05,.50,.95])*w.sum(),np.cumsum(w[i]),x[i]).tolist()

def panels(m,key,p,extra=None):
    q=np.array([f.center[:] for f in m.polygons])*1000.
    x,y,z=q.T
    label=np.zeros(len(x),int)
    axis=np.array([0.,0.,1.])
    if key=='Dress':
        # Dress darts and side seams. The skirt and bodice turn relative to each
        # other at the waist. Allow the skirt grain to fan toward the hem.
        label=np.floor((np.arctan2(x,-y)+np.pi/8)*4/np.pi).astype(int)%8
        label+=8*(z<1095.)
    if key=='0973':
        label=(y>0.).astype(int)+2*(x<0.)
    if key in ('0938','0939','0941','0942'):
        side=np.sign(x.mean())
        axis=unit(np.array([-.678*side,0.,.735]))
        label=(y>7.).astype(int)
    if key=='0940':
        # Separate rear gores, and lower flare from waist.
        label=(x<0.).astype(int)+2*(z<1095.)
    if key=='0937':
        label=(x<0.).astype(int)+2*(y>7.)
    normals=np.array([f.normal[:] for f in m.polygons])
    # Split only at existing boundaries, panel divisions, hard returns and
    # non-manifold edges. Work on virtual corners, never mark the source edges.
    edges=[[] for _ in m.edges]
    root=np.array([l.index for l in m.loops])
    def find(i):
        while root[i]!=i:root[i]=root[root[i]];i=root[i]
        return i
    for face in m.polygons:
        ids=list(face.loop_indices)
        for i,j in zip(ids,ids[1:]+ids[:1]):
            edges[m.loops[i].edge_index].append((face.index,i,j))
    for adj in edges:
        if len(adj)!=2:continue
        (a,i,j),(b,k,l)=adj
        if extra is not None and extra[a]!=extra[b]:continue
        if label[a]!=label[b] or normals[a]@normals[b]<.59:continue
        if m.loops[i].vertex_index!=m.loops[l].vertex_index:continue
        root[find(i)]=find(l);root[find(j)]=find(k)
    ix=np.unique([find(i) for i in range(len(root))],return_inverse=True)[1]
    return ix,axis

def orient(ys):
    out=np.empty((len(ys),2,2))
    out[:,:,1]=ys
    out[:,0,0]=ys[:,1];out[:,1,0]=-ys[:,0]
    return out
def solve(tri,local,direction,area,weight):
    n=int(tri.max())+1
    # Jacobian of UV wrt orthonormal in-surface coordinates.
    A=np.linalg.inv(local)@np.array([[-1.,1.,0.],[-1.,0.,1.]])
    At=A.transpose(0,2,1)*area[:,None,None]
    K=At@A
    adj=[[] for _ in range(n)]
    for i,j,k in tri:
        adj[i].append(j);adj[j].append(k);adj[k].append(i)
    todo=set(range(n));parts=[]
    while todo:
        li=[todo.pop()]
        for i in li:
            for j in adj[i]:
                if j in todo:todo.remove(j);li.append(j)
        parts.append(np.array(li,int))
    gp=np.empty(n,int);idp=np.empty(n,int)
    for i,li in enumerate(parts):gp[li]=i;idp[li]=np.arange(len(li))
    solvers=[]
    for i,li in enumerate(parts):
        idx=np.flatnonzero(gp[tri[:,0]]==i)
        if not len(idx):continue
        nn=len(li);ids=idp[tri[idx]]
        L=np.zeros((nn,nn));np.add.at(L,(ids[:,:,None],ids[:,None,:]),K[idx])
        L[0,0]+=1.
        inv=np.linalg.inv(L)
        solvers.append((li,inv))
    aim=orient(direction)
    Q=aim
    uv=np.empty((n,2))
    for step in range(18):
        rhs=np.zeros_like(uv)
        np.add.at(rhs,tri,At@Q)
        for li,inv in solvers:uv[li]=inv@rhs[li]
        J=A@uv[tri]
        # Closest proper rotation. Bias toward the projected warp in low-slope areas.
        yy=unit(J[:,:,1]+np.stack((-J[:,1,0],J[:,0,0]),axis=1))
        Q=orient(unit(yy+(direction*weight[:,None])*.08))
    return uv[tri],len(solvers)
def apply(o,key):
    m=o.data;m.calc_loop_triangles()
    p=np.array([v.co[:] for v in m.vertices])*1000.
    f=np.array([t.vertices[:]for t in m.loop_triangles])
    loops=np.array([t.loops[:]for t in m.loop_triangles])
    pi=np.array([t.polygon_index for t in m.loop_triangles])
    if any(mod.type=='TRIANGULATE' and mod.quad_method=='FIXED' for mod in o.modifiers):
        # Use the actual diagonal chosen by the fixed triangulation modifier.
        seen=set()
        for j,k in enumerate(pi):
            face=m.polygons[k]
            if len(face.vertices)==4:
                a,b,c,d=face.loop_indices
                loops[j]=[a,c,d] if k in seen else [a,b,c]
                seen.add(k)
        f=np.array([l.vertex_index for l in m.loops])[loops]
    ix,axis=panels(m,key,p)
    a,b,c=p[f].transpose(1,0,2)
    nn=np.cross(b-a,c-a)
    area=norm(nn)*.5
    assert area.min()>1.e-6
    tx=unit(b-a);ty=unit(np.cross(nn,tx))
    tangent=np.stack([tx,ty],axis=1)
    local=(p[f[:,1:]]-a[:,None])@tangent.transpose(0,2,1)
    projected=tangent@axis
    wt=norm(projected)
    direction=unit(projected)
    direction[wt<.0001]=[0,1]
    uv,parts=solve(ix[loops],local,direction,area,wt)
    flat=np.zeros((len(ix),2))
    flat[loops]=uv
    def stats(flat):
        u=flat[loops];d=u[:,1:]-u[:,:1]
        J=np.linalg.inv(local)@d
        sig=np.linalg.svd(J,compute_uv=False)
        return np.linalg.det(J),sig,J
    det,sig,J=stats(flat)
    extra=np.zeros(len(m.polygons),int)
    for it in range(3):
        bad=(det<=0)|(sig[:,0]>1.28)|(sig[:,1]<.76)
        if not bad.any():break
        if it==2:
            bad=(det<=0)|(sig[:,0]>1.45)|(sig[:,1]<.63)
            if not bad.any():break
            extra[pi[bad]]=1000+pi[bad]
        else:
            extra[pi[bad]]+=1<<it
        ix,axis=panels(m,key,p,extra)
        uv,parts=solve(ix[loops],local,direction,area,wt)
        flat[loops]=uv
        det,sig,J=stats(flat)
    print('UV',key,len(f),parts,'flipped',int((det<=0).sum()),'min',np.min(det),'ratio',pct(sig[:,0]/np.maximum(sig[:,1],1.e-9)),'density',wpct(np.sqrt(abs(det)),area),flush=True)
    flat=np.array(flat/PERIOD,dtype='f')
    saved=[(l.name,l.active,l.active_render) for l in m.uv_layers]
    uv=m.uv_layers.new(name=UV,do_init=False)
    uv.data.foreach_set('uv',flat.ravel())
    for name,act,rend in saved:
        if act:m.uv_layers[name].active=True
        if rend:m.uv_layers[name].active_render=True
    m.update()
    assert [(l.name,l.active,l.active_render)for l in m.uv_layers if l.name!=UV]==saved
    checked=np.array([v.uv[:]for v in m.uv_layers[UV].data])
    assert np.array_equal(checked,flat)
    det,sig,J=stats(checked*PERIOD)
    assert det.min()>0 and np.isfinite(checked).all(),(key,det.min())
    # Angle only where there is a meaningful projection of the reference warp.
    warp=unit(np.linalg.inv(J)[:,1,:])
    angle=np.degrees(np.arccos(np.clip(np.abs((warp*direction).sum(1)),0,1)))
    return dict(uv_name=UV,repeat_mm=PERIOD,charts=parts,surface_mm2=float(area.sum()),triangles=len(f),
                old_layers=saved,flipped=int((det<0).sum()),degenerate=int((det==0).sum()),
                mm_per_repeat_p05_p50_p95=wpct(PERIOD/np.sqrt(det),area),
                direction_error_deg_p05_p50_p95=wpct(angle,area*(wt>.5)),
                anisotropy_p05_p50_p95=wpct(sig[:,0]/sig[:,1],area),
                anisotropy_max=float(np.max(sig[:,0]/sig[:,1])),
                repeat_32mm_within_10pct_surface_pct=float(100*area[abs(1/np.sqrt(det)-1)<.10].sum()/area.sum()))



objects={o.name.split(' / ')[-1]:o for o in sc.objects}
for k in ['Dress','0973','0937','0938','0939','0940','0941','0942']:
 if k not in objects:continue
 a=objects[k];apply(a,k)
