"""V50 contact feasibility, only three selected frames. No in-place changes or solver invocation.
Run in a separate process: python -B -X utf8 PhysicsResearch/E3/v50/probe.py
Requires project root containing V48, V49, V50. Output goes next to this script.
"""
import os,sys,hashlib,json,zipfile,csv,gzip,time
from pathlib import Path
P=Path(__file__).resolve().parent
project=next(a for a in P.parents if (a/'V50/Rig/seams50.json').is_file() and (a/'V49/Baseline.sha256').is_file())
V=project/'V50'
sys.dont_write_bytecode=True
os.environ['NUMBA_CACHE_DIR']=str(P/'jit')
for k in ('NUMBA_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
from scipy.spatial import cKDTree
from numba import njit
from math import ceil
def load(f):return json.loads(f.read_bytes())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def writeout(name,rows):
    with (output/name).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def tojson(name,o):
    with (output/name).open('x',encoding='utf8') as f:
        json.dump(o,f,ensure_ascii=False,indent=1,allow_nan=False,default=lambda x:x.tolist())
clips={'legacy':49,'overhead':26,'guide':37}
sources=['Rig/seams50.json','Rig/cloth50.json','Rig/ease50.npz','Rig/selvage50.json','Rig/Blender/strip50.npy','Rig/Blender/split.npz','Rig/rig156.json','Model/Web/garments50.json','Model/Web/character-static.glb.gz','Model/Web/static-full.json','Model/Web/turn.json','Motion/catalog.json','Motion/Clips/full.gz','Motion/Clips/turn.gz','Physics/engine/skin.py','Physics/engine/legacy_input.py','Physics/engine/__init__.py','Physics/Anatomy/body.npz','Cache/Web/full-contact.gz','Cache/Web/turn-contact.gz','Cache/Web/legacy-overlay.gz','Validation/V50/V50-seams.csv','Runtime/src/Garments.js','Tailor/audit50.py']
for c in clips:
    sources.extend([f'Motion/Clips/{c}.bin',f'Cache/Anatomy/Delta/{c}.npz'])
    for suffix in (['overlay'] if c=='legacy' else ['pose','collision']):
        sources.append(f'Cache/SolverOutput/{c}-{suffix}.gz')
def hashes():
    files={}
    for version,used in [('V49',['Model/Web/character-static.glb.gz','Model/Web/static-full.json']),('V50',sources)]:
        folder=project/version;manifest=folder/'Baseline.sha256'
        known={s[66:]:s[:64] for s in manifest.read_text('utf-8-sig').splitlines() if s}
        files[version+'/Baseline.sha256']=sha(manifest)
        for f in used:
            h=sha(folder/f);assert h==known[f],f
            files[version+'/'+f]=h
    for f in ['V50/README.md','V48/QA/geometry.py','3D角色网页/基石少女-V50-服装结构及接触质量验收标准.md']:
        files[f]=sha(project/f)
    assert files['V50/Cache/SolverOutput/legacy-overlay.gz']==files['V50/Cache/Web/legacy-overlay.gz']
    return files
start=time.perf_counter()
fingerprints=hashes()
sys.path[:0]=[str(V/'Physics'),str(project/'V48/QA')]
from engine import skin as gl,legacy_input as legacy
from geometry import build_forest,nearest,ray_hits,refit,crossing
assert gl.root==V/'Physics' and Path(nearest._cache.cache_path).is_relative_to(P)
catalog={i['id']:i for i in load(V/'Motion/catalog.json')['clips']}
body=dict(np.load(V/'Physics/Anatomy/body.npz'))
seams=load(V/'Rig/seams50.json')
cloth=load(V/'Rig/cloth50.json')
panels=load(V/'Model/Web/garments50.json')
pairs=np.array(seams['pairs'])
assert np.array_equal(pairs,panels[0]['seamPairs'])
assert cloth['GLB']==gl.meta['assetHash']
assert all(np.array_equal(x[pairs[:,0]],x[pairs[:,1]]) for x in [gl.xyz,gl.ids,gl.w])
parts=(937,938,939,940,943)
tag=np.full(len(gl.xyz),-1,int)
for name,(a,n) in gl.meta['objs'].items():tag[a:a+n]=int(name[-4:])
m={k:np.array(cloth['mapping'][str(k)]) for k in parts}
assert np.array_equal(np.load(V/'Rig/Blender/strip50.npy')[m[943]],gl.xyz[gl.sel(943)])
for k in parts[:-1]:
    with np.load(V/'Rig/Blender/split.npz') as split:assert np.array_equal(m[k],split[gl.key(k)])
rest={k:gl.xyz[gl.sel(k)]*1000 for k in parts}
gauge=dict(np.load(V/'Rig/ease50.npz'))
with (V/'Validation/V50/V50-seams.csv').open(encoding='utf-8-sig') as f:
    original={r['clip']:r for r in csv.DictReader(f) if r['clip'] in clips and int(r['index'])==clips[r['clip']]}
norm=lambda v:np.linalg.norm(v,axis=-1)
def names(k,i):
    h=gl.sel(k).start+i
    return '|'.join(f"{gl.rig[j]['name']}={a:.6f}" for j,a in zip(gl.ids[h],gl.w[h]) if a>0)
def oldcompare():
    # Reconstruct E2 mapping directly from frozen V49, not from V50 labels.
    root=project/'V49/Model/Web'
    raw=gzip.decompress((root/'character-static.glb.gz').read_bytes())
    meta=load(root/'static-full.json')
    assert hashlib.sha256(raw).hexdigest()==meta['assetHash']
    head=int.from_bytes(raw[12:16],'little');g=json.loads(raw[20:20+head])
    def block(ix):
        acc=g['accessors'][ix];buf=g['bufferViews'][acc['bufferView']]
        return 28+head+buf.get('byteOffset',0)+acc.get('byteOffset',0)
    prim=g['meshes'][0]['primitives']
    vv=np.frombuffer(raw,np.uint8,36*meta['n'],block(prim[0]['attributes']['POSITION'])).reshape(-1,36)
    def tri(p):
        ix=p['indices'];a=g['accessors'][ix]
        return np.frombuffer(raw,{5123:'<u2',5125:'<u4'}[a['componentType']],a['count'],block(ix))
    idx=np.concatenate([tri(p) for p in prim]).astype(int).reshape(-1,3)
    def boundary(k):
        a,n=meta['objs'][gl.key(k)];s=gl.sel(k)
        assert (s.start,s.stop)==(a,a+n)
        pts=vv[s,:12].view('<f4').astype(float)
        _,base,lab=np.unique(pts.round(6),axis=0,return_index=True,return_inverse=True)
        topo=idx[(idx[:,0]>=a)&(idx[:,0]<a+n)]-a
        assert np.array_equal(topo,gl.tris(k))
        t=lab.ravel()[topo]
        e,count=np.unique(np.sort(np.r_[t[:,:2],t[:,1:],t[:,[2,0]]],axis=1),axis=0,return_counts=True)
        return pts,base[e[count==1]]
    data={k:boundary(k) for k in parts}
    def correspond(k,j):
        p,e=data[k];q,b=data[j];idx=np.unique(b)
        dist,near=cKDTree(q[idx]).query(p);dest=idx[near]
        allowed={tuple(sorted(x)) for x in b}
        ids=np.unique([a for a in e[(dist[e]<.0001).all(1)] if tuple(sorted(dest[a])) in allowed])
        return set(zip(ids,dest[ids]))
    out={}
    for k in parts:
        sl=gl.sel(k);count=len(gl.xyz[sl])
        info=dict(n_glb=count,canonical=len(np.unique(m[k])),positions_changed=int((gl.V[sl,:12]!=vv[sl,:12]).any(1).sum()),skin_bytes_changed=int((gl.V[sl,24:]!=vv[sl,24:]).any(1).sum()))
        if k!=943:
            old=correspond(k,943) if k in [938,939] else set((b,a) for a,b in correspond(943,k))
            now={(r['local'][0],r['strip'][0]) for r in seams['rows'] if r['piece']==k}
            info.update(v49_e2_pairs=len(old),v50_pairs=len(now),common=len(old&now),v50_only=sorted(now-old),v49_only=sorted(old-now),v50_splits=seams['parts'][str(k)]['global_splits'])
        out[k]=info
    return out
def delta_at(c,i):
    z=V/f'Cache/Anatomy/Delta/{c}.npz'
    with np.load(z) as packed:ids=packed['body_idx']
    # Read only the required row of a long compressed body array.
    with zipfile.ZipFile(z) as arc,arc.open('body.npy') as f:
        version=np.lib.format.read_magic(f)
        assert version==(1,0)
        shape,fortran,dtype=np.lib.format.read_array_header_1_0(f)
        assert not fortran and shape[1:]==(len(ids),3)
        n=len(ids)*3*dtype.itemsize
        f.seek(f.tell()+n*i)
        delta=np.frombuffer(f.read(n),dtype).reshape(-1,3)
    return ids,delta
def replay(c,i):
    anim=np.fromfile(V/catalog[c]['path'],'<f4').reshape(-1,156,7)
    assert fingerprints['V50/'+catalog[c]['path']]==catalog[c]['sha256']
    R,B=(a[0] for a in gl.matrices(anim[[i]]))
    def lbs(p,ids,w):
        return sum(w[:,u,None]*(np.einsum('nab,nb->na',R[js],p-gl.bind[js])+B[js]) for u,js in enumerate(ids.T))
    b=lbs(body['pos'],body['ids'],body['weights'])
    bi,dx=delta_at(c,i);b[bi]+=dx
    delta=np.zeros_like(gl.xyz);response=delta.copy()
    if c=='legacy':
        blocks,base=legacy.read(anim)
        for idx,vec,units,curve in blocks:
            delta[idx]+=vec*(float(curve[i])*units)
        packs=[base,legacy.decode(V/'Cache/Web/legacy-overlay.gz',tag,len(anim))[0]]
    else:
        packs=[legacy.decode(V/f'Cache/SolverOutput/{c}-{suffix}.gz',tag,len(anim))[0] for suffix in ('pose','collision')]
    for pack in packs:
        for ids,vec in pack.get(i,()):response[ids]+=vec*.00001
    def pose(k):
        s=gl.sel(k)
        return (lbs(gl.xyz[s]+delta[s],gl.ids[s],gl.w[s])+response[s])*1000
    pre={k:pose(k) for k in parts}
    # Match Garments.stitch at the bind offset and world contact attribute layers.
    for attr in [delta,response]:attr[pairs[:,0]]=attr[pairs[:,1]]
    post={k:pose(k) for k in parts}
    return b*1000,pre,post

axes=np.array([[.37214731,.6135907,.9799271],[-.60413,.99121,-.39771],[.29361,-.61413,-.90865],[-.13321,-.86173,.09147],[.81391,.11237,-.59971]])
@njit
def query(points,V,T,N,B):
    result=np.empty(len(points));votes=np.zeros(len(points),np.int32)
    for h in range(len(points)):
        p=points[h]
        for a in axes:votes[h]+=ray_hits(V,T,N,B,0,p,a,False)%2
        result[h]=nearest(V,T,N,B,0,p)*(-1 if votes[h]>=3 else 1)
    return result,votes
@njit
def check(V,T,N,B):
    pairs=0;length=0.
    for i in range(len(T)):
        a,b,c=T[i];k=0
        while k<len(N):
            skip=False
            for j in range(3):
                if min(V[a,j],V[b,j],V[c,j])>B[k,j+3] or max(V[a,j],V[b,j],V[c,j])<B[k,j]:skip=True;break
            if skip:k=N[k,0];continue
            for h in range(max(i+1,N[k,1]),N[k,1]+N[k,2]):
                if a in T[h] or b in T[h] or c in T[h]:continue
                _,_,l,_=crossing(V,T,i,h)
                if l>0:pairs+=1;length+=l
            k+=1
    return pairs,length
def scene(b):
    f=body['faces']
    idx,n,_=build_forest(body['pos'],f,np.zeros(len(f),'i'))
    t=np.ascontiguousarray(f[idx])
    return b,t,n,refit(b,t,n)
def peak_edges(z,k):
    i=gl.tris(k)
    e=np.unique(np.sort(np.r_[i[:,:2],i[:,1:],i[:,[2,0]]],axis=1),axis=0)
    if k!=943:e=e[gauge[str(k)+'_mm'][e].min(1)<=seams['parts'][str(k)]['release_mm']]
    d=norm(rest[k][e[:,0]]-rest[k][e[:,1]])
    value=norm(z[k][e[:,0]]-z[k][e[:,1]])
    return e,d,value


def boundary(k):
    # V50 sleeve aliases use UV splits beyond the Blender weld. Reconstruct physical adjacency.
    p=rest[k]
    _,lab=np.unique(p.round(3),axis=0,return_inverse=True)
    lab=lab.ravel();t=lab[gl.tris(k)]
    e,count=np.unique(np.sort(np.r_[t[:,:2],t[:,1:],t[:,[2,0]]],axis=1),axis=0,return_counts=True)
    return lab,{tuple(edge) for edge in e[count==1]}
def shared(k):
    a,x=boundary(k);b,y=boundary(943)
    rows=[r for r in seams['rows'] if r['piece']==k]
    def paired(r,s):
        i,j=sorted([a[r['local'][0]],a[s['local'][0]]])
        h,l=sorted([b[r['strip'][0]],b[s['strip'][0]]])
        return (i,j) in x and (h,l) in y
    return [(r,s) for h,r in enumerate(rows) for s in rows[h+1:] if paired(r,s)]
def interior_sample(z,scene):
    # Final dynamic triangle grid. Barycentric spacing <= 1 mm. Includes all nodes and edges.
    tri=gl.tris(943)
    pts=[];face_ids=[]
    for j,t in enumerate(tri):
        a,b,c=z[943][t]
        n=max(1,ceil(max(norm(a-b),norm(c-a),norm(b-c))))
        u,v=np.tril_indices(n+1);x=a+(u-v)[:,None]/n*(b-a)+v[:,None]/n*(c-a)
        pts.append(x);face_ids.extend([j]*len(x))
    pts=np.vstack(pts);f=np.array(face_ids)
    side=rest[943][tri[f,0],0]>0
    d,v=query(pts,*scene)
    out={}
    for k,mask in [('L',side),('R',~side)]:
        j=np.where(mask)[0][d[mask].argmin()]
        out[k]=dict(strip_surface_min_mm=d[j],strip_triangle=tri[f[j]],strip_mm_xyz=pts[j],strip_surface_votes=v[j],strip_surface_nonunanimous=int(np.sum(mask & (v>0) & (v<5))),samples=int(mask.sum()))
    return out
def tagged(r):
    return 'L' if rest[943][r['strip'][0],0]>0 else 'R'
def ids(x):return ' '.join(map(str,x))
def point_report(z,pre,s,info,summary):
    p=z[943];d,v=query(p,*s)
    uv=[];point=[];edge=[]
    for n in np.unique(m[943]):
        k=np.flatnonzero(m[943]==n)
        i=k[0]
        assert norm(p[k]-p[i]).max()<1e-6
        side='L' if rest[943][i,0]>0 else 'R'
        uv.append(dict(**info,side=side,strip_blender=n,strip_glb=ids(k),clearance_mm=d[i],inside_votes=v[i],xyz_mm=ids(p[i]),weights=names(943,i)))
    for r in seams['rows']:
        k=r['piece'];i=r['strip'][0];j=r['local'][0]
        u,vv=r['local'],r['strip']
        def err(t):return float(norm(t[k][u,None,:]-t[943][None,vv,:]).max())
        point.append(dict(**info,side=tagged(r),piece=k,strip_glb=ids(vv),strip_blender=m[943][i],piece_glb=ids(u),piece_blender=ids(np.unique(m[k][u])),bind_gap_mm=err(rest),unstitched_gap_mm=err(pre),final_gap_mm=err(z),clearance_mm=d[i],inside_votes=v[i],depth_bound_1mm=max(0.,-d[i]-1),weights=names(943,i)))
    for k in (937,938,939,940):
        for r,t in shared(k):
            i,j=r['strip'][0],t['strip'][0]
            a,b=r['local'][0],t['local'][0]
            length=norm(p[j]-p[i]);n=max(1,ceil(length/.5))
            w=np.linspace(0,1,n+1)[:,None]
            x=p[i]+w*(p[j]-p[i]);y=z[k][a]+w*(z[k][b]-z[k][a])
            sd,sv=query(x,*s)
            h=int(sd.argmin())
            edge.append(dict(**info,side=tagged(r),piece=k,strip_glb=ids((i,j)),piece_glb=ids((a,b)),strip_blender=ids(m[943][[i,j]]),n=n+1,min_clearance_mm=sd[h],inside_votes=sv[h],at_fraction=w[h,0],gap_mm=norm(x-y).max(),ratio=length/norm(rest[943][i]-rest[943][j])))
    for side,k in [('L',938),('R',939)]:
        q=[r for r in point if r['piece']==k];assert all(r['side']==side for r in q)
        e=[r for r in edge if r['piece']==k]
        g=min(q,key=lambda r:r['clearance_mm'])
        alluv=[r for r in uv if r['side']==side]
        h=min(alluv,key=lambda r:r['clearance_mm'])
        summary[side].update(sleeve=k,pairs=len(q),gap_max_mm=max(r['final_gap_mm'] for r in q),unstitched_gap_mm=max(r['unstitched_gap_mm'] for r in q),clearance_min_mm=g['clearance_mm'],strip_glb=g['strip_glb'],piece_glb=g['piece_glb'],strip_blender=g['strip_blender'],neg=sum(r['clearance_mm']<0 for r in q),below_minus3=sum(r['clearance_mm']< -3 for r in q),strip_nodes=len(alluv),strip_min_mm=h['clearance_mm'],strip_min_glb=h['strip_glb'],strip_min_blender=h['strip_blender'],edge_count=len(e),edge_clearance_mm=min(r['min_clearance_mm'] for r in e),edge_gap_mm=max(r['gap_mm'] for r in e))
    assert len(point)==203 and len(uv)==208
    return point,uv,edge
def strain(c,z,info,summary):
    rows=[];checks=[]
    for k in parts:
        e,d,v=peak_edges(z,k)
        ratio=v/d
        attached={i for r in seams['rows'] if r['piece']==k for i in r['local']}
        for side in ('L','R'):
            isleft=rest[k][e[:,0],0]>0;side_mask=isleft if side=='L' else ~isleft
            attached_mask=np.isin(e,list(attached)).any(1)
            for zone,mask in [('release',side_mask),('touching',side_mask&attached_mask)]:
                if not mask.any():continue
                q=np.where(mask)[0][ratio[mask].argmax()]
                a,b=e[q]
                rows.append(dict(**info,side=side,piece=k,zone=zone,n=int(mask.sum()),max_ratio=ratio[q],strain_pct=(ratio[q]-1)*100,p95_ratio=np.percentile(ratio[mask],95),min_ratio=ratio[mask].min(),peak_edge_glb=ids(e[q]),peak_edge_blender=ids(m[k][e[q]]),rest_mm=d[q],length_mm=v[q],max_extension_mm=(v-d)[mask].max(),weights_a=names(k,a),weights_b=names(k,b)))
                if k in (938,939):
                    summary[side].update({zone+'_ratio':ratio[q],zone+'_peak_edge':ids(e[q]),zone+'_rest_mm':d[q],zone+'_dynamic_mm':v[q]})
        if k in (938,939):
            for key,value in [('max_ratio',ratio.max()),('p95_ratio',np.percentile(ratio,95)),('min_ratio',ratio.min()),('max_delta_mm',(v-d).max())]:
                checks.append(abs(value-float(original[c][str(k)+'_'+key])))
    assert max(checks)<1e-6
    return rows,max(checks)
def main():
    tri=body['faces']
    de=np.r_[tri[:,:2],tri[:,1:],tri[:,[2,0]]]
    assert len(np.unique(de,axis=0))==len(de) and np.all(np.unique(np.sort(de,axis=1),axis=0,return_counts=True)[1]==2)
    old=oldcompare()
    print('mapping',old,flush=True)
    allframes=[];points=[];strip=[];edges=[];gauges=[];errors=[]
    for c,index in clips.items():
        frame=int(original[c]['frame'])
        assert frame==[i for a,b in catalog[c]['timeline'] for i in range(a,b+1)][index-1]
        b,x,z=replay(c,index-1)
        s=scene(b);n,l=check(*s)
        info=dict(clip=c,index=index,timeline=frame,body_self_pairs=n,body_self_mm=l,sign_scope='screen_only' if n else 'no_detected_crossing')
        summary=interior_sample(z,s)
        q,u,e=point_report(z,x,s,info,summary)
        g,err=strain(c,z,info,summary)
        errors.append(err)
        points+=q;strip+=u;edges+=e;gauges+=g
        for side,t in summary.items():
            allframes.append(dict(**info,side=side,**t))
            print(c,side,n,t,flush=True)
    assert max(p['final_gap_mm'] for p in points)<1e-6
    assert hashes()==fingerprints
    output.mkdir()
    for name,r in [('paired.csv',points),('strip.csv',strip),('edges.csv',edges),('strain.csv',gauges)]:
        writeout(name,r)
    summary=dict(fingerprints=fingerprints,probe_sha256=sha(Path(__file__)),mapping=old,body_vertices=len(body['pos']),body_faces=len(tri),closed_oriented_topology=True,sign='positive outside, negative inside, mm; parity majority of five nonaligned rays; screen_only on body crossing',max_error_vs_V50_seams_csv=max(errors),seconds=time.perf_counter()-start,measurements=allframes)
    tojson('summary.json',summary)
    print('passed, output',output.name,'delta',max(errors),'elapsed',summary['seconds'])
if __name__=='__main__':
    assert __debug__
    output=P/('data' if not (P/'data').exists() else 'recheck-'+str(time.time_ns()))
    main()


