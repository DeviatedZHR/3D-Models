"""V52.8 wearable sections / Blender 5.3.
Blender arguments after -- : [C2] [demo | draft FILE | file FILE] [--verify].
demo uses V52.7/R2 for all cases; draft and demo write to Temp only.
Then run Web/section528.ps1 to rasterise both figures.
"""
import bpy,sys,math,hashlib,json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
tmp=D/'Temp';tmp.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
demo='demo' in args;draft='draft' in args;test=demo or draft
chosen=next((v for v in args if v in ('C1','C2','C3')),None)
if demo:src=next((D.parent/'V52.7/Blender').glob('*.blend'))
elif draft or 'file' in args:src=Path(args[args.index('draft' if draft else 'file')+1]).resolve()
else:src=next((D/'Blender').glob('*.blend'))
if chosen is None and (D/'Audit/build.json').exists():
 meta=json.loads((D/'Audit/build.json').read_bytes());chosen=meta.get('pick',meta.get('chosen',None))
if chosen is None and test:chosen='C2'
assert chosen in ('C1','C2','C3'),"Supply selected C version"
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
C=bpy.context
scenes={sc.get('trial'):sc for sc in bpy.data.scenes}
sides=(-32.,32.); levels=(1350.,1323.,1314.,1277.)
anchors=[(sides[0],1320.),(sides[1],1326.),(0.,1323.)]
planes=[('middle','中央纵剖',0,0.),('left','左侧纵剖',0,sides[0]),('right','右侧纵剖',0,sides[1]),
        ('star','星冠横剖',2,levels[0]),('wings','翼根横剖',2,levels[1]),('loop','底座横剖',2,levels[2]),('bottom','下缘横剖',2,levels[3])]
rise=3./32;oblique_length=math.hypot(1.,rise)
layer_info={
 'body':('人体','#bb526c',3.7,['0972']),
 'inner':('白裙','#008f80',3.8,['Dress']),
 'coat':('外衣','#5a73ab',3.5,['0940']),
 'lapel':('翻领','#173688',4.1,['0937']),
 'sash':('浅蓝飘带','#119fd1',3.5,['0950']),
 'silk':('白丝带','#9360b2',3.7,['0948','0949']),
 'metal':('扣件','#925631',3.5,['Metal','Pin']),
 'seat':('托架','#649900',4.4,['Seat']),
 'ring':('穿带环','#dd6619',4.6,[]),
 'base':('底座','#724040',4.1,[]),
 'crown':('冠脊','#a6770e',4.2,[]),
 'pin':('垂尖','#754373',4.3,[])}
idmap={n:k for k,(_,_,_,ids) in layer_info.items() for n in ids}
def gather(sc):
    C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
    dg=C.evaluated_depsgraph_get()
    out={g:[] for g in layer_info};ids=[];parts={}
    for ob in sc.objects:
        n=ob.get('id524',ob.get('id523',''))
        if ob.type!='MESH' or n not in idmap:continue
        ids.append((n,ob.name))
        o=ob.evaluated_get(dg);me=o.data
        p=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',p.ravel())
        m=np.asarray(o.matrix_world);p=(p@m[:3,:3].T+m[:3,3])*[1000,-1000,1000]
        me.calc_loop_triangles()
        f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',f.ravel())
        tris=p[f]
        if n in ('Metal','Seat'):
            attr=me.attributes['H21_part' if n=='Metal' else 'MountPart']
            ii=np.empty(len(attr.data),'i');attr.data.foreach_get('value',ii)
            fi=np.empty(len(f),'i');me.loop_triangles.foreach_get('polygon_index',fi)
            tags=ii[fi]
            if n=='Metal':
                parts['rim']=tris[tags==2]
                for j,k in [(0,'ring'),(3,'base'),(4,'crown')]:
                    out[k].append(tris[tags==j]);assert np.any(tags==j),(n,k)
            else:
                for j,k in [(1,'padL'),(2,'padR'),(3,'beam'),(4,'stud')]:parts[k]=tris[tags==j]
        if n=='Pin':parts['pin']=tris;out['pin'].append(tris)
        out[idmap[n]].append(tris)
    if not out['pin']:out['pin'].append(np.empty((0,3,3)))
    for k in layer_info:assert out[k],(k,sc.name,ids)
    return {n:np.concatenate(v) for n,v in out.items()},ids,parts

def collect_metal(sc):
    C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
    dg=C.evaluated_depsgraph_get()
    parts={}
    for ob in sc.objects:
        n=ob.get('id524',ob.get('id523',''))
        if ob.type!='MESH' or n not in ('0957','0969','0970','Metal','Pin','Seat','Dress'):continue
        o=ob.evaluated_get(dg);me=o.data
        p=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',p.ravel())
        m=np.asarray(o.matrix_world);p=(p@m[:3,:3].T+m[:3,3])*[1000,-1000,1000]
        me.calc_loop_triangles()
        f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',f.ravel())
        tris=p[f]
        parts[n]=tris
        if n=='Metal':
            attr=me.attributes['H21_part']
            ii=np.empty(len(attr.data),'i');attr.data.foreach_get('value',ii)
            fi=np.empty(len(f),'i');me.loop_triangles.foreach_get('polygon_index',fi)
            tags=ii[fi]
            for tag in (0,1,2,3,4,6,10):parts['part'+str(tag)]=tris[tags==tag]
    return parts
def triangles(g):
    a,ind=np.unique(g.reshape(-1,3),axis=0,return_inverse=True)
    faces=ind.reshape(-1,3)
    tree=BVHTree.FromPolygons(a.tolist(),faces.tolist(),all_triangles=True)
    edges=np.unique(np.sort(np.stack((faces.ravel(),np.roll(faces,-1,axis=1).ravel()),axis=-1),axis=1),axis=0)
    return a,tree,a[edges]

def metric(aa,bb):
    # A minimum of two disjoint triangle soups occurs at vertex-face
    # or edge-edge. Explicit overlap handles crossing triangles separately.
    p,A,ea=aa;q,B,eb=bb
    overlaps=A.overlap(B)
    if overlaps:return dict(mm=0.,overlap_pairs=len(overlaps))
    best=float("inf")
    for rev,pnts,target,dst in [(False,p,q,B),(True,q,p,A)]:
        if rev:
            delta=np.maximum(np.maximum(target.min(0)-pnts,pnts-target.max(0)),0.)
            pnts=pnts[(delta*delta).sum(axis=1)<(best+.002)**2]
        for pt in pnts:
            x,_,idx,d=dst.find_nearest(pt)
            if d is None:continue
            if d<best:
                best=float(d);ax,bx=(np.array(x),pt) if rev else (pt,np.array(x))
    # All edge pairs with mutually separated bounding boxes have a known lower bound.
    # The .002 mm margin accounts for the single-precision BVH above.
    amin=ea.min(1);amax=ea.max(1);bmin=eb.min(1);bmax=eb.max(1)
    sep=lambda l,r,u,v:np.maximum(np.maximum(l-v,u-r),0.)
    sq=lambda x:np.sum(x*x,axis=-1)
    dot=lambda a,b:np.sum(a*b,axis=-1)
    lo=sq(sep(amin,amax,bmin.min(0),bmax.max(0)))<(best+.002)**2
    ea=ea[lo];amin=amin[lo];amax=amax[lo]
    if len(ea):
        ok=sq(sep(bmin,bmax,amin.min(0),amax.max(0)))<(best+.002)**2
        eb=eb[ok];bmin=bmin[ok];bmax=bmax[ok]
        # Compute exact pairwise box separation in small chunks.
        for start in range(0,len(ea),48):
            s=slice(start,start+48)
            mask=sq(sep(amin[s,None,:],amax[s,None,:],bmin,bmax))<(best+.002)**2
            i,j=np.where(mask)
            if not len(i):continue
            a0,a1=ea[start+i].transpose(1,0,2);b0,b1=eb[j].transpose(1,0,2)
            u=a1-a0;v=b1-b0;w=a0-b0
            a=sq(u);c=sq(v);b=dot(u,v);d=dot(u,w);e=dot(v,w)
            det=a*c-b*b
            det[det<=1.e-16]=np.nan
            r=(b*e-c*d)/det;t=(a*e-b*d)/det
            keep=(r>0)&(r<1)&(t>0)&(t<1)
            if not keep.any():continue
            pa=a0[keep]+r[keep,None]*u[keep];pb=b0[keep]+t[keep,None]*v[keep]
            dist=sq(pa-pb);idx=np.argmin(dist)
            if dist[idx]<best**2:best=float(np.sqrt(dist[idx]));ax=pa[idx];bx=pb[idx]
    assert math.isfinite(best)
    return dict(mm=float(np.linalg.norm(ax-bx)),source=ax.tolist(),target=bx.tolist(),overlap_pairs=0)
def nearest(tris,parts,tip,top):
    # Components are intact in these distance calculations, including hidden side faces.
    to={k:triangles(tris[k]) for k in ('inner','lapel','coat')}
    result={}
    for k in ('ring','base','crown','padL','padR','beam','stud','pin'):
        t=tris.get(k,parts.get(k))
        if t is None or not t.size:continue
        src=triangles(t)
        row={n:metric(src,q) for n,q in to.items()}
        j=min(row,key=lambda n:row[n]['mm'])
        row.update(closest=j,min_mm=row[j]['mm'])
        result[k]=row
    # Axial upper probe and perpendicular 3-D distance at exactly the same point.
    for name,pt in [('tip',top)]:
        row={}
        for label,(_,bvh,_) in to.items():
            x,_,idx,d=bvh.find_nearest(pt)
            row[label]=dict(mm=float(np.linalg.norm(pt-np.array(x))),source=pt.tolist(),target=list(x))
        j=min(row,key=lambda n:row[n]['mm'])
        row.update(closest=j,min_mm=row[j]['mm'])
        result[name]=row
    return result


def cut(tris,axis,value):
    # Half-open straddle convention prevents double-counting a face on a section plane.
    d=tris[:,:,axis]-value
    a=tris[(d.max(axis=1)>0)&(d.min(axis=1)<=0)]
    if not len(a):return np.empty((0,2,3))
    b=np.roll(a,1,axis=1);cross=(a[:,:,axis]>value)!=(b[:,:,axis]>value)
    u,v=a[cross],b[cross]
    p=u+(v-u)*((value-u[:,axis])/(v[:,axis]-u[:,axis]))[:,None]
    seg=p.reshape(-1,2,3)
    return seg[np.linalg.norm(seg[:,0]-seg[:,1],axis=1)>1.e-7]
def depths(segments,axis,value):
    d=segments[:,:,axis]-value
    i=(d.min(axis=1)<=1.e-7)&(d.max(axis=1)>=-1.e-7)&(abs(d[:,0]-d[:,1])>1.e-7)
    a,b=segments[i,0],segments[i,1]
    p=a+(b-a)*((value-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]
    return sorted(float(u) for u in p[:,1] if u>=0)
def probe(cuts,x,z,vertical=True):
    a={n:depths(v,2 if vertical else 0,z if vertical else x) for n,v in cuts.items()}
    cloth=max(((max(a[n]),n) for n in ['inner','lapel','coat'] if a[n]),default=(None,None))
    rec=dict(X=x,Z=z,front_cloth=cloth[1],front_D=cloth[0],rays=a)
    for k in ['seat','metal','ring','base','crown']:
        rec[k+'_rear']=min(a[k]) if a[k] else None
        rec[k+'_inner']=min(a[k])-max(a['inner']) if a[k] and a['inner'] else None
        rec[k+'_gap']=min(a[k])-cloth[0] if a[k] and cloth[0] is not None else None
    rec['dress_body']=max(a['inner'])-max(a['body']) if a['inner'] and a['body'] else None
    return rec
def inspect(key):
    trial='R'+key
    if demo or (draft and trial not in scenes):trial='RR2'
    sc=scenes[trial];tris,ids,parts=gather(sc)
    cuts={k:{n:cut(t,axis,value) for n,t in tris.items()} for k,_,axis,value in planes}
    # A second section follows the slope of the beam. In this plane D stays fixed
    # and S increases by sqrt(1+(3/32)^2) mm for each mm of X.
    def beam_cut(t):
        a=t.copy()
        a[:,:,2]-=1323+rise*a[:,:,0]
        return cut(a,2,0.)
    cuts['beam']={n:beam_cut(t) for n,t in tris.items()}
    cuts['rim']={n:cut(t,2,1338.) for n,t in tris.items()}
    cuts['rim']['rim_only']=cut(parts['rim'],2,1338.)
    band=cuts['rim']['rim_only'].reshape(-1,3)
    assert len(band)>2
    rim=dict(Z=1338.,left=band[np.argmin(band[:,0])].tolist(),right=band[np.argmax(band[:,0])].tolist(),outer_width=float(np.ptp(band[:,0])),inner_width=float(band[band[:,0]>0,0].min()-band[band[:,0]<0,0].max()))
    m=tris['metal'].reshape(-1,3)
    tip=float(cuts['middle']['crown'][:,:,2].max())
    top=probe(cuts['middle'],0.,tip-.2)
    x=float(m[:,0].max())-.5
    edge={n:cut(t,0,x) for n,t in tris.items()};z0=m[m[:,0].argmax(),2]
    ze=edge['metal'][:,:,2];ze=ze[np.abs(ze-z0)<5];z=float((ze.min()+ze.max())*.5)
    wings={n:cut(t,2,z) for n,t in tris.items()}
    wing=probe(wings,x,z,False);mirror=probe(wings,-x,z,False)
    samples={n:probe(cuts[n],x,z) for n,(x,z) in zip(['left','right','middle'],anchors)}
    for n,_,axis,z in planes:
        if axis!=2: continue
        samples[n]=probe(cuts[n],0.,z,False)
        # Independent extraction in perpendicular plane.
        for x0,k in [(0.,'middle'),(sides[0],'left'),(sides[1],'right')]:
            a=probe(cuts[k],x0,z);b=probe(cuts[n],x0,z,False)
            for metric in ('metal_gap','seat_gap','dress_body'):
                if a[metric] is not None and b[metric] is not None:
                    assert abs(a[metric]-b[metric])<1.e-3,(key,k,n,metric,a[metric],b[metric])
    for n,(x,z) in zip(['left','right','middle'],anchors):
        m_check=probe(cuts['beam'],x,z,False)
        for metric in ('metal_gap','seat_gap','dress_body'):
            a,b=samples[n][metric],m_check[metric]
            if a is not None and b is not None:assert abs(a-b)<.001,(key,n,metric,a,b)
    for flag,X in [('wallL',-8.),('wallR',8.),('wallL12',-12.),('wallR12',12.)]:
        samples[flag]=probe(cuts['loop'],X,1314.,False)
        b=probe({n:cut(t,0,X)for n,t in tris.items()},X,1314.)
        assert all(abs(samples[flag][k]-b[k])<.001 for k in ('ring_gap','base_gap','dress_body') if b[k]!=None and samples[flag][k]!=None)
    # Track a common material height on the ring in addition to the fixed Z=1314 plane.
    wallz=float(np.max(tris['ring'][:,:,2]))-14.
    wallcut={n:cut(t,2,wallz)for n,t in tris.items()}
    for flag,X in [('ringL',-12.),('ringR',12.)]:
        samples[flag]=probe(wallcut,X,wallz,False)
    top_point=np.array([0.,top['crown_rear'],tip-.2])
    from mathutils import Vector
    from mathutils.geometry import closest_point_on_tri
    def weights(point,tri):
        a,b,c=tri
        u,v=np.linalg.lstsq(np.array([b-a,c-a]).T,point-a,rcond=None)[0]
        return np.array([1.-u-v,u,v])
    idx=min(range(len(tris['crown'])),key=lambda i: (closest_point_on_tri(Vector(top_point),*map(Vector,tris['crown'][i]))-Vector(top_point)).length)
    bary=weights(top_point,tris['crown'][idx])
    assert abs(bary@tris['crown'][idx]-top_point).max()<.002
    tracked[key]=(idx,bary,len(tris['crown']))
    close=nearest(tris,parts,tip,top_point)
    print(key,'nearest',[(k,round(r['min_mm'],3),r['closest'])for k,r in close.items()],flush=True)
    row=dict(nearest=close,rim_slice=rim,ring_wall_Z=wallz,trial=sc['trial'],objects=ids,top_Z=tip,top=top,wing=wing,wingMirror=mirror,width_X_mm=float(np.ptp(m[:,0])) if key!='H0' else float(np.ptp(m[m[:,2]>1314,0])),
             samples=samples,segments={k:{n:len(s) for n,s in v.items()} for k,v in cuts.items()})
    print(key,'top',top['metal_gap'],'wing',wing['metal_gap'],'mount',[(i,samples[i]['seat_gap'])for i in ('left','right','middle')],flush=True)
    return row,cuts
codes=['R2','C1','C2','C3','D1','D2','D3']
aud={};series={};seen={};tracked={}
for key in codes:
    trial='R'+key if not demo and 'R'+key in scenes else 'RR2'
    if trial not in seen:seen[trial]=inspect(key)
    aud[key],series[key]=seen[trial]
if not test:assert all(aud[k]['trial']=='R'+k for k in codes)
storage={}
for key in ['H0']+codes:
    trial='R'+key
    if (key!='H0' and demo) or (draft and trial not in scenes):
        trial='RR2'
    if draft and trial not in scenes:continue
    for name,t in collect_metal(scenes[trial]).items():
        storage[key+'_'+name]=t
if '--verify' in args:
    with np.load(tmp/'section-raw.npz',allow_pickle=False) as source:
        assert set(storage.keys())==set(source.files)
        for k,t in storage.items():assert np.array_equal(t,source[k]),k
        print('VERIFIED',len(storage),'mesh groups',flush=True)
else:
    np.savez(tmp/'section-raw.npz',**storage)
other={}
if not demo and (not draft or 'Ronly' not in args):
    for pose in 'AUB':
        for key in codes:
            t=pose+key
            if t not in scenes:continue
            if key not in tracked and draft:continue
            tris,ids,parts=gather(scenes[t])
            idx,bary,sz=tracked[key]
            assert len(tris['crown'])==sz
            pt=bary@tris['crown'][idx]
            other[t]=nearest(tris,parts,None,pt)
            print(t,'tip to dress',round(other[t]['tip']['inner']['mm'],3),'ring to surface',round(other[t]['ring']['min_mm'],3),flush=True)
data=dict(blend=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),unit='mm',pose='R',frame=1,chosen=chosen,
          axes='X right in front view, D=-Y to front, Z up. The sections show the front half of each model.',
          method='D of rear component minus D of frontmost Dress, 0937 or 0940 at X,Z. Metal includes the visible piece, optional Pin and all its subparts (base, ring and crown are also tabulated separately); excludes ribbons and Seat. Signed axial difference. Null where a component is absent. Crown point 0.2 mm below the zenith at X0. Wing 0.5 inside maximum X. Wall probes at Z1314 and at 14 mm below the highest point of the ring.',
          nearest_method='3D triangle to triangle on frame 1. Blender BVH for overlaps and vertex-to-face, double precision edge-to-edge with bounding-box rejection. Tip uses the crown point of the axial probe. Source and target are witness points in X,D,Z mm. A nearest distance disregards intervening parts, does not imply line of sight, force or gap through the assembly. Ring=H21_part 0, base=3, crown=4, padL/R, beam and stud=MountPart 1..4.',
          planes=planes,oblique='Z=1323+3X/32, S=X*sqrt(1+(3/32)^2)',probe_XZ=anchors,cases=aud,other_poses=other,other_method='Other pose values use evaluated geometry. The near-tip point is transferred with barycentric coordinates of the corresponding crown face from its R pose. A=standard, U=raised arms, B=forward lean. Measurements in mm and per component, not contact forces.')
out=tmp/'section-readings.json' if test else D/'Audit/sections.json'
if '--verify' in args:
    assert json.loads(out.read_bytes())==json.loads(json.dumps(data,allow_nan=False))
    print('VERIFIED',out.name);sys.exit(0)
else:out.write_text(json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False),'utf8')

# Each graph uses isotropic millimetre axes and the same scale across all variants.
scale=3.0
panel=678;origin=245;W=origin+panel*4+37
base='#152d52';dim='#506780';minor='#edf2f7';major='#cfdae7';mark='#be2944';teal='#146a79'
labels={k:k for k in codes}
short={'R2':'上版对照', 'C1':'原版倾角','C2':'自然浅弧','C3':'低曲率','D1':'轻度增厚','D2':'原版比例','D3':'加强浮雕'}
descriptions=['前方 →','前方 →','前方 →','前方 ↑','前方 ↑','前方 ↑','前方 ↑']
def rect(x,y,w,h,fill,rx=0,stroke='none',sw=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}" stroke="{stroke}" stroke-width="{sw}"/>')
def path(d,color,sw=1.6,dash='none',alpha=1.):
    svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash}" opacity="{alpha}"/>')
def line(x1,y1,x2,y2,c,w=1.6,dash='none'):
    path(f'M{x1} {y1}L{x2} {y2}',c,w,dash)
def txt(x,y,s,pt=22,c=base,b=False,anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-weight="{700 if b else 400}" font-size="{pt}" text-anchor="{anchor}">{s}</text>')
def dot(x,y,r,c):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="white" stroke-width="1.3"/>')
def fmt(v):
    if v is None:return '—'
    return ('≈0' if abs(v)<.005 else f'{v:.2f}' if abs(v)<2 else f'{v:.1f}')
def plot(x,y,n,axis,cuts,case,key,clip):
    vertical=axis==0;oblique=n=='beam';wall=n=='wall'
    u,v=(1,2) if vertical else (0,1)
    xmin,xmax=(0,200) if vertical else (-100,100)
    ymin,ymax=(1215,1400) if vertical else (20,180) if n=='star' else (40,200)
    if oblique:xmin,xmax,ymin,ymax=-50,50,75,165
    fac=scale*2 if oblique else scale
    grid=5 if oblique else 10
    if n=='rim':xmin,xmax,ymin,ymax=-60,60,60,160;fac=5;grid=5
    if wall:xmin,xmax,ymin,ymax=-30,30,80,165;fac=10;grid=5
    bold=grid*4
    sx=lambda p:x+fac*(p-xmin)
    sy=lambda p:y+fac*(ymax-p)
    w=(xmax-xmin)*fac;h=(ymax-ymin)*fac
    rect(x,y,w,h,'#fbfcfe')
    svg.append(f'<clipPath id="clip{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#clip{clip})">')
    for tick in range(xmin,xmax+1,grid):line(sx(tick),y,sx(tick),y+h,minor if tick%bold else major,1.2)
    for tick in range(math.ceil(ymin/grid)*grid,ymax+1,grid):line(x,sy(tick),x+w,sy(tick),minor if tick%bold else major,1.2)
    if oblique:
        for xx in [0,*sides]:line(sx(xx*oblique_length),y,sx(xx*oblique_length),y+h,'#a5b4ca',1.7,'7 6')
    elif wall:
        for xx in (-12.,0.,12.):line(sx(xx),y,sx(xx),y+h,'#a5b4ca',1.7,'7 6')
    elif vertical:
        for z in levels:line(x,sy(z),x+w,sy(z),'#a5b4ca',1.7,'7 6')
    else:
        for xx in [0,*sides]:line(sx(xx),y,sx(xx),y+h,'#a5b4ca',1.7,'7 6')
    for k,(_,c,width,ids) in layer_info.items():
        seg=cuts[k]
        if oblique:seg=seg*[oblique_length,1.,1.]
        keep=(seg[:,:,u].max(axis=1)>=xmin)&(seg[:,:,u].min(axis=1)<=xmax)&(seg[:,:,v].max(axis=1)>=ymin)&(seg[:,:,v].min(axis=1)<=ymax)
        d=''.join(f'M{sx(a[u]):.2f} {sy(a[v]):.2f}L{sx(b[u]):.2f} {sy(b[v]):.2f}' for a,b in seg[keep])
        if d:path(d,c,width)
    if n=='rim':
        seg=cuts['rim_only']
        d=''.join(f'M{sx(a[u]):.2f} {sy(a[v]):.2f}L{sx(b[u]):.2f} {sy(b[v]):.2f}' for a,b in seg)
        path(d,'#cf6d12',5.1)
    svg.append('</g>')
    rect(x,y,w,h,'none',3,major,1.45)
    if vertical:
        for t in (1240,1280,1320,1360):txt(x-9,sy(t)+7,t,18,dim,False,'end')
        for t in (0,40,80,120,160):txt(sx(t),y+h+25,t,18,dim,False,'middle')
        txt(x-10,y+20,'Z',19,dim,True,'end')
        txt(x+w,y+h+25,'D',19,dim,True,'end')
    elif n=='rim':
        for t in (60,80,100,120,140):txt(x-9,sy(t)+7,t,18,dim,False,'end')
        for t in (-40,-20,0,20,40):txt(sx(t),y+h+25,t,18,dim,False,'middle')
        txt(x-10,y+18,'D',19,dim,True,'end')
        txt(x+w,y+h+25,'X',19,dim,True,'end')
        r=case['rim_slice'];m1,m2=r['left'],r['right'];a1=sx(m1[0]);a2=sx(m2[0]);yc=sy(145)
        line(a1,yc,a2,yc,mark,2.6)
        for a,b in ((a1,sy(m1[1])),(a2,sy(m2[1]))):
            line(a,yc-8,a,b,mark,1.8,'6 4')
            dot(a,b,4.6,mark);dot(a,yc,3.5,mark)
        rect(sx(0)-60,yc-20,120,40,'#ffebef',6)
        txt(sx(0),yc+9,fmt(r['outer_width']),25,mark,True,'middle')
        txt(sx(0),yc+48,"内宽 %.1f"%r['inner_width'],22,dim,True,'middle')
    elif wall:
        for t in (80,100,120,140,160):txt(x-9,sy(t)+7,t,18,dim,False,'end')
        for t in (-25,-12,0,12,25):txt(sx(t),y+h+25,t,18,dim,False,'middle')
        txt(x-10,y-1,'D',19,dim,True,'end')
        txt(x+w,y+h+25,'X',19,dim,True,'end')
    elif oblique:
        for t in (80,100,120,140,160):txt(x-9,sy(t)+7,t,18,dim,False,'end')
        for t in (-40,-20,0,20,40):txt(sx(t),y+h+25,t,18,dim,False,'middle')
        txt(x-10,y+6,'D',19,dim,True,'end')
        txt(x+w,y+h+25,'S',19,dim,True,'end')
    else:
        for t in (40,80,120,160):
            if t>ymin+1:txt(x-9,sy(t)+7,t,18,dim,False,'end')
        for t in (-80,-40,0,40,80):txt(sx(t),y+h+25,t,18,dim,False,'middle')
        txt(x-10,y+20,'D',19,dim,True,'end')
        txt(x+w,y+h+25,'X',19,dim,True,'end')
    def marker(m,kind,shift=1,inner=False):
        metric=kind+('_inner' if inner else '_gap')
        if not m or m[metric] is None:return
        c=teal if kind=='seat' else '#b95a11' if kind=='ring' else mark
        val=m[metric];rear=m[kind+'_rear'];cl=rear-val
        if vertical:
            ax=sx(cl);bx=sx(rear);ay=by=sy(m['Z'])
            lx=(ax+bx)*.5+(-220 if n!='middle' else 0)
            ly=max(y+23,ay-57 if n!='middle' else ay-32)
        else:
            ax=bx=sx(m['X']);ay=sy(cl);by=sy(rear)
            lx=ax+shift*109;ly=min(ay,by)-(116 if shift==0 else 77)
            if wall:
                lx=ax+shift*92;ly=(ay+by)/2 if shift else y+51
        lx=max(x+56,min(x+w-56,lx));ly=max(y+25,min(y+h-23,ly))
        line(ax,ay,bx,by,c,2.9,'6 4' if abs(val)>4 else 'none')
        line(lx,ly,(ax+bx)/2,(ay+by)/2 if (not wall or shift) else by,c,1.8)
        for xx,yy in [(ax,ay),(bx,by)]:dot(xx,yy,4.6,c)
        rect(lx-52,ly-18,104,36,'#e1f4f2' if kind=='seat' else '#fff0d5' if kind=='ring' else '#ffebef',5)
        txt(lx,ly+8,fmt(val),23,c,True,'middle')
    if n=='middle':marker(case['top'],'crown',inner=True)
    elif n in ('left','right'):
        m=case['samples'][n]
        marker(m,'seat' if m['seat_gap'] is not None else 'metal')
    elif n=='star':marker(case['samples']['star'],'metal')
    elif n=='loop':marker(case['samples']['loop'],'base',inner=True)
    elif n=='wall':
        marker(case['samples']['wallL12'],'ring',-1,True)
        marker(case['samples']['wallR12'],'ring',1,True)
        marker(case['samples']['loop'],'base',0,True)
    elif n=='wings':
        c=case['samples']['wings']
        if c['seat_gap'] is not None: marker(c,'seat',0)
        for j,q in enumerate(sides):
            m=probe(cuts,q,levels[1],False);marker(m,'metal',1 if j else -1)
def inset(x,y,n,cuts,clip):
    # Both pads in the same local longitudinal crop, centred at the mounting height.
    ox=99.;oz=anchors[0 if n=='left' else 1][1]
    fac=7.5;w=300;h=180
    sx=lambda v:x+(v-ox)*fac
    sy=lambda v:y+90+(oz-v)*fac
    rect(x,y,w,h,'#f8fafe',3)
    svg.append(f'<clipPath id="cut{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#cut{clip})">')
    for tick in range(100,140,5):line(sx(tick),y,sx(tick),y+h,minor if tick%10 else major,1.5)
    for tick in (-10,-5,0,5,10):line(x,sy(oz+tick),x+w,sy(oz+tick),major,1.4)
    line(x,sy(oz),x+w,sy(oz),'#849cb4',1.7,'7 6')
    for k,(_,c,width,ids)in layer_info.items():
        seg=cuts[k]
        valid=(seg[:,:,1].max(axis=1)>=ox)&(seg[:,:,1].min(axis=1)<=ox+40)&(seg[:,:,2].max(axis=1)>=oz-12)&(seg[:,:,2].min(axis=1)<=oz+12)
        d=''.join(f'M{sx(a[1]):.2f} {sy(a[2]):.2f}L{sx(b[1]):.2f} {sy(b[2]):.2f}' for a,b in seg[valid])
        if d:path(d,c,2.75)
    svg.append('</g>');rect(x,y,w,h,'none',3,major,1.4)
    txt(x+6,y+25,'左' if n=='left' else '右',21,dim,True)
    for v in (100,110,120,130):txt(sx(v),y+h+23,v,18,dim,False,'middle')

def page(tag,code_list,headline,lead):
    global svg
    heights=[555]*3+[480]*4+[540,850]+([500] if tag=='style' else [])
    ystart=338;sumtop=ystart+sum(h+52 for h in heights)+12
    detailtop=sumtop;sumtop+=241
    footer=sumtop+843;H=footer+310
    svg=[f"""<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;overflow:hidden}}text{{font-family:"Microsoft YaHei","Segoe UI",sans-serif;font-variant-numeric:tabular-nums}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">"""]
    rect(0,0,W,H,'#eef3f9')
    rect(42,0,W-84,8,'#233e66')
    txt(45,86,headline,52,base,True)
    txt(46,139,lead,27,dim)
    txt(W-45,77,'基石少女　V52.8',33,base,True,'end')
    txt(W-45,134,'静态剖面　 /　自然垂臂　 /　毫米'+('　·　排版测试' if test else ''),25,dim,False,'end')
    for j,(k,(name,color,sw,_)) in enumerate(layer_info.items()):
        if k=='pin' and tag=='fit' and not any(series[z]['middle']['pin'].size for z in code_list):continue
        x=49+136*j
        line(x,194,x+33,194,color,6.5)
        txt(x+40,203,name,22,base,True)
    for x,c,desc in [(1690,mark,'扣背距'),(1880,teal,'托架距'),(2070,'#b95a11','环壁距')]:
        line(x,194,x+54,194,c,3,'6 4');dot(x,194,5,c);dot(x+54,194,5,c)
        txt(x+70,203,desc,25,c,True)
    txt(W-45,203,'01–07 小格 10 mm　·　D = −Y 指向角色正前方',24,dim,False,'end')
    for i,key in enumerate(code_list):
        x=origin+panel*i;dark=i>0
        rect(x,244,panel-10,74,'#204775' if dark else '#dae5f4',9)
        txt(x+22,293,labels[key],35,'white' if dark else base,True)
        txt(x+157,291,short[key],25,'#e5efff' if dark else base,True)
        val=aud[key]['top_Z'];width=aud[key]['width_X_mm'];txt(x+panel-30,291,f'翼宽 {width:.1f}　上尖 Z {val:.1f}',22,'#e5efff' if dark else dim,False,'end')
    y=ystart
    for j,((n,title,axis,val),hi) in enumerate(zip(planes+[('beam','托梁斜剖',3,0.),('wall','环壁横剖',2,1314.),('rim','外圈横剖',2,1338.)],heights)):
        rect(40,y-4,192,hi+38,'#e0eaf6',10)
        mid=y+hi*.5
        txt(136,mid-57,f'{j+1:02}',27,dim,True,'middle')
        txt(136,mid-4,title,29,base,True,'middle')
        if n=='beam':
            txt(136,mid+43,'三点共面 ×2',24,teal,True,'middle')
            txt(136,mid+88,'每格 5 mm',23,base,False,'middle')
            txt(136,mid+129,'前方 ↑',22,dim,False,'middle')
        elif n=='rim':
            txt(136,mid+43,'Z = 1338',24,base,False,'middle')
            txt(136,mid+88,'每格 5 mm',23,base,False,'middle')
            txt(136,mid+129,'前方 ↑',22,dim,False,'middle')
            txt(136,mid+177,'双槽截面宽',23,'#b95a11',True,'middle')
        elif n=='wall':
            txt(136,mid+43,'Z = 1314',24,base,False,'middle')
            txt(136,mid+88,'每格 5 mm',23,base,False,'middle')
            txt(136,mid+129,'前方 ↑',22,dim,False,'middle')
            txt(136,mid+196,'环壁　±12',23,'#b95a11',True,'middle')
            txt(136,mid+238,'底座　0',23,mark,True,'middle')
            txt(136,mid+280,'沿 D 至白裙',23,dim,False,'middle')
        else:
            txt(136,mid+43,('X'if axis==0 else'Z')+f' = {val:g}',24,base,False,'middle')
            txt(136,mid+91,descriptions[j],22,dim,False,'middle')
        for i,key in enumerate(code_list):
            x=origin+panel*i
            rect(x,y-4,panel-10,hi+38,'white',8)
            plot(x+55,y+3,n,axis,series[key]["loop" if n=="wall" else n],aud[key],key,tag+str(j)+str(i))
        y+=hi+52
    rect(40,detailtop,192,216,'#dcefeb',10)
    txt(136,detailtop+47,'固定点局部',27,teal,True,'middle')
    txt(136,detailtop+90,'纵剖 ×2.5',24,base,False,'middle')
    txt(136,detailtop+136,'每格 5 mm',23,dim,False,'middle')
    txt(136,detailtop+178,'前方 →',22,dim,False,'middle')
    for i,key in enumerate(code_list):
        x=origin+panel*i
        rect(x,detailtop,panel-10,216,'white',8)
        for j,n in enumerate(('left','right')):
            inset(x+24+319*j,detailtop+7,n,series[key][n],tag+n+str(i))

    rows=[
      ('星尖到白裙',lambda m:m['top']['crown_inner'],lambda m:'尖顶下 0.2'),
      ('星冠到白裙',lambda m:m['samples']['star']['crown_inner'],lambda m:'冠脊 Z1350'),
      ('托架到白裙',lambda m:m['samples']['middle']['seat_inner'],lambda m:'中线 Z1323'),
      ('底座到白裙',lambda m:m['samples']['loop']['base_inner'],lambda m:'中线 Z1314'),
      ('环壁到白裙',lambda m:m['samples']['ringL']['ring_inner'],lambda m:'左 X−12 / Z%.1f'%m['ring_wall_Z']),
      ('环壁到白裙',lambda m:m['samples']['ringR']['ring_inner'],lambda m:'右 X+12 / Z%.1f'%m['ring_wall_Z']),
      ('固定片到翻领',lambda m:m['samples']['left']['seat_gap'],lambda m:'左贴片中心'),
      ('固定片到翻领',lambda m:m['samples']['right']['seat_gap'],lambda m:'右贴片中心'),
      ('星尖到白裙',lambda m:m['nearest']['tip']['inner']['mm'],lambda m:'尖顶下 0.2'),
      ('底座到白裙',lambda m:m['nearest']['base']['inner']['mm'],lambda m:'整件底座'),
      ('环壁到白裙',lambda m:m['nearest']['ring']['inner']['mm'],lambda m:'整件穿带环'),
      ('环壁到衣层',lambda m:m['nearest']['ring']['min_mm'],lambda m:'最近层 · '+layer_info[m['nearest']['ring']['closest']][0]),
      ('固定片到翻领',lambda m:m['nearest']['padL']['lapel']['mm'],lambda m:'左贴片'),
      ('固定片到翻领',lambda m:m['nearest']['padR']['lapel']['mm'],lambda m:'右贴片')]
    rect(40,sumtop,W-80,815,'#fff',12)
    offset=0
    for j,(title,fn,desc) in enumerate(rows):
        if j in [0,8]:
            start=sumtop+offset+5
            rect(45,start,W-90,47,'#e4ebf5' if j==0 else '#dcefeb',5)
            txt(54,start+32,'前后轴向距离' if j==0 else '三维最近距离',24,base if j==0 else teal,True)
            for i,key in enumerate(code_list):
                x=origin+panel*i
                txt(x+22,start+32,key,25,dim,True)
                txt(x+panel*.60,start+32,'前后间距 / mm' if j==0 else '最短直线 / mm',22,dim,True,'middle')
            offset+=56
        yy=sumtop+offset+34
        txt(54,yy,title,23,base,True)
        for i,key in enumerate(code_list):
            x=origin+panel*i
            txt(x+22,yy,desc(aud[key]),21,dim,False,'start')
            val=fn(aud[key])
            txt(x+panel*.60,yy,'—' if val is None else (f'{val:.3f}' if abs(val)<1 else f'{val:.2f}'),27,mark if j<6 else teal,True,'middle')
        line(53,yy+13,W-58,yy+13,minor)
        offset+=49
    for i,(head,text)in enumerate([
      ('读图','前方沿 D 轴，纵剖向右、横剖向上。按第 1 帧求值后的三角网格截取，灰虚线为交叉剖面，空白表示该处未切到表面。彩线为便于区分而加粗，间距以数值为准。'),
      ('斜剖','第 08 行沿左右固定片中心切开托架，截面 Z = 1323 + 3X / 32，横坐标 S 为沿线距离。局部放大图左侧固定点 Z = 1320，右侧 Z = 1326。'),
      ('环壁','第 09 行固定在 Z = 1314。橙线分别测 X = ±12 处的穿带环后缘，红线测中线底座。表内轴向环壁读数随环移动，测量高度为各版环顶下 14 mm。'),
      ('量法','第 04 行测星冠处最靠内的扣件，表内冠脊读数仅取冠脊。三维距离按分件的最近点求取，星尖取冠脊顶下 0.2 mm 处中线后缘。最近衣层从白裙、外衣及翻领中选取。'),
      ('边界','分件到白裙的距离可以跨过其他零件或衣层，不等于无遮挡的空隙。所有读数均不计丝带，破折号表示未切到所测部件。静态几何不能说明接触压力和动态防穿插效果。')]):
        txt(45,footer+30+55*i,head,25,base,True)
        txt(160,footer+30+55*i,text,24,dim)
    svg.append('</svg>')
    (tmp/('section-'+tag+'.html')).write_text(''.join(svg),'utf8')
    return dict(tag=tag,width=W,height=H,test=test,src=src.name)
jobs=[page('fit',codes[:4],'胸扣弧度与衣层剖面','R2 为上版圆角菱形。沿同一水平与垂直切面，比较星冠向后收拢的幅度、带环间隙和固定片位置。'),
      page('style',[chosen,'D1','D2','D3'],'胸扣厚度与衣层剖面',f'以 {chosen} 为弧度基准。第 10 行橙色线条单列双槽主环。金属局部法向厚度见「侧影与曲率」。')]
(tmp/'section-jobs.json').write_text(json.dumps(jobs,ensure_ascii=False),'utf8')
