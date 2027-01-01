"""Run after the V50 garment solve. Independent loading and triangle intersections.
The first triangle group is the new underbodice. Units: millimetres.
"""
from pathlib import Path
import sys, os, csv, json, hashlib, gzip, numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial.transform import Rotation
folder=Path(__file__).resolve().parent
root=folder.parent
os.environ.setdefault('NUMBA_CACHE_DIR',str(folder/'__pycache__'))
sys.path.insert(0,str(root/'Physics'/'engine'))
import skin as src
from triangle import njit,crossing,build_forest,refit,skin
@njit(cache=True,nogil=True)
def intersections(V,T,N,r,labels,shared,zones,tally):
    b=refit(V,T,N)
    stats=np.zeros((13,5))
    stack=np.zeros((192,2),np.int32)
    for group in range(len(r)+1):
        yoke=group==len(r)
        y0=r[4] if yoke else r[group]
        top=1
        stack[0]=r[1] if yoke else r[0],y0
        while top:
            top-=1
            x,y=stack[top,0],stack[top,1]
            if x>y or b[x,0]>b[y,3] or b[x,3]<b[y,0] or b[x,1]>b[y,4] or b[x,4]<b[y,1] or b[x,2]>b[y,5] or b[x,5]<b[y,2]:continue
            if N[x,2]==0 or N[y,2]==0:
                if x==y:
                    a,d=x+1,N[x,1]
                    stack[top,0],stack[top,1]=a,a
                    stack[top+1,0],stack[top+1,1]=a,d
                    stack[top+2,0],stack[top+2,1]=d,d
                    top+=3;continue
                if N[x,2]==0 and (N[y,2]>0 or N[x,0]-x>=N[y,0]-y):
                    stack[top,0],stack[top,1]=x+1,y
                    stack[top+1,0],stack[top+1,1]=N[x,1],y
                else:
                    stack[top,0],stack[top,1]=x,y+1
                    stack[top+1,0],stack[top+1,1]=x,N[y,1]
                top+=2;continue
            for i in range(N[x,1],N[x,1]+N[x,2]):
                for j in range(max(i+1,N[y,1]),N[y,1]+N[y,2]):
                    common=False
                    for d in range(3):
                        a=shared[i,d]
                        if a==shared[j,0] or a==shared[j,1] or a==shared[j,2]:common=True;break
                    if common and y0==r[0]:continue
                    p,l,L,h=crossing(V,T,i,j)
                    if L<=0.:continue
                    k=(zones[j] if labels[i]==1 else 12) if yoke else labels[j]
                    if common:stats[k,4]+=1;continue
                    s=stats[k];s[0]+=1;s[1]+=L;s[2]=max(s[2],h)
                    if s[3]<L:s[3]=L
                    if tally.size and not yoke:tally[k,i]+=L
    return stats
def read_garment(k):
    s=src.sel(k)
    return dict(pos=src.xyz[s],weights=src.w[s],ids=src.ids[s],faces=src.tris(k))
names=['self','torso','limbs','hands','legs','shorts','dress','yoke','coat','bib_front_vs_body','bib_back_vs_body','neck_vs_body','bib_vs_limbs']
L=dict(np.load(folder/'lining.npz'))
D={975:L,972:dict(np.load(root/'Physics/Anatomy/body.npz')),973:dict(np.load(root/'Physics/Anatomy/shorts.npz'))}
for k in (946,947,940):D[k]=read_garment(k)
def prepare():
    starts={};t=[];m=[];labels=[];p=[];ids=[];w=[];a=0
    for k,d in D.items():
        starts[k]=a
        z=d['faces']
        if k==972:
            f=d['region'][z]
            f=np.where(f[:,1]==f[:,2],f[:,1],f[:,0])
            labels.append(np.select([f<=3,f<=7,f<=9],[1,2,3],4))
        else:labels.append(np.full(len(z),{975:0,973:5,946:6,947:7,940:8}[k]))
        t.append(z+a);m.append(np.full(len(z),len(m)))
        p.append(d['pos']);ids.append(d['ids']);w.append(d['weights']);a+=len(d['pos'])
    p=np.concatenate(p).astype(float)*1000
    t=np.ascontiguousarray(np.concatenate(t),'i')
    idx,N,roots=build_forest(p,t,np.concatenate(m))
    T=t[idx];labels=np.concatenate(labels)[idx].astype('i')
    _,u=np.unique(np.round(p,4),axis=0,return_inverse=True)
    a,b,c=p[t[0:len(L['faces'])]].transpose(1,0,2)
    n0=np.cross(b-a,c-a)
    return starts,p,np.ascontiguousarray(np.concatenate(ids),'i'),np.ascontiguousarray(np.concatenate(w),'d'),N,T,np.array(list(roots.values()),'i'),labels,u.ravel()[T],n0
starts,p,ids,w,N,T,r,labels,shared,n0=prepare()
X=p[T].mean(1)
zones=np.where(X[:,2]>1384,11,np.where(X[:,1]>10,10,9)).astype('i')
def placement(k):return np.arange(starts[k],starts[k]+len(D[k]['pos']))
n=len(L['pos']);a=np.where(L['anchors']>=0)[0]
a2=np.array([next(int(j-src.sel(k).start+starts[k])for k in (946,947)if src.sel(k).start<=j<src.sel(k).stop)for j in L['anchors'][a]])
def link(ids):
    f=np.full(ids.shape,-1,dtype=int)
    for k in (946,947,940):
        s=src.sel(k);take=(s.start<=ids)&(ids<s.stop);f[take]=ids[take]-s.start+starts[k]
    return f
Findex=link(L['fade_index'])-starts[946]
def packet(file,delta):
    b=gzip.decompress(file.read_bytes());o=4+int.from_bytes(b[:4],'little')
    lo,hi,groups=json.loads(b[4:o])
    for kind,key,rows,k in groups:
        ii=np.frombuffer(b,'<u4',k,o);o+=4*k
        l=len(rows)*k*3
        if key in ('Game_0946','Game_0947','Game_0940'):
            y=link(ii)
            dx=np.frombuffer(b,'<i2',l,o).reshape(len(rows),k,3)
            delta[np.ix_(rows,y-starts[946])]+=dx*.01
        o+=3*l
    assert o==len(b)
def read(path):
    clip=path.stem;A=np.fromfile(path,'<f4').reshape(-1,156,7)
    rotation=Rotation.from_quat(A[:,:,:4].reshape(-1,4)).as_matrix().reshape(-1,156,3,3)
    trans=(A[:,:,4:]-np.einsum('nbij,bj->nbi',rotation,src.bind))*1000
    M=np.concatenate([rotation,trans[...,None]],3)
    d=dict(np.load(root/'Cache/Anatomy/Delta'/f'{clip}.npz'))
    delta=np.zeros((len(A),len(p)-starts[946],3))
    fit=None
    if clip=='legacy':
        packet(root/'Cache/Web/legacy-overlay.gz',delta)
        assert (root/'Cache/Web/legacy-overlay.gz').read_bytes()==(root/'Cache/SolverOutput/legacy-overlay.gz').read_bytes()
        from legacy_input import read as history
        from Physics.engine.seam50 import inherit
        blocks,contacts=history(A);fit=np.zeros_like(delta)
        for ind,v,s,q in inherit(blocks):
            y=link(ind);h=y>=0
            if h.any():fit[:,y[h]-starts[946]]+=v[None,h]*(q[:,None,None].astype(float)*s*1000)
        ramp=np.einsum('nq,fnqi->fni',L['fade_weight'],fit[:,Findex])
        keyframes=np.load(folder/'fit50.npz')
        j=keyframes['ids']
        check=np.zeros_like(ramp[:,j])
        for u in range(4):
            check+=w[j,u][None,:,None]*np.einsum('fmjk,fmk->fmj',M[:,ids[j,u],:,:3],ramp[:,j])
        err=np.max(abs(check-keyframes['dx'].astype(float)*1000))
        print('Blender post-bind vs runtime bind-space transfer (mm)',err)
        assert err<.0001
        for frame,items in contacts.items():
            for ind,v in items:
                y=link(ind);h=y>=0
                delta[frame,y[h]-starts[946]]+=v[h]*.01
    else:
        for kind in ('pose','collision'):
            packet(root/'Cache/SolverOutput'/f'{clip}-{kind}.gz',delta)
    return M,d,fit,delta
def frame(M,d,fit,delta,f,raw=False):
    R=M[f]
    Q=p
    if fit is not None and not raw:
        Q=p.copy()
        Q[starts[946]:]+=fit[f]
        Q[a]+=fit[f][a2-starts[946]]
        Q[:n]+=np.einsum('nk,nkj->nj',L['fade_weight'],fit[f][Findex])
    V=skin(Q,ids,w,R)
    if not raw:
        D=np.zeros((len(body),3))
        D[d['body_idx']]=d['body'][f].astype(float)*1000
        V[starts[972]:starts[973]]+=D
        V[starts[973]+d['shorts_idx']]+=d['shorts'][f].astype(float)*1000
        V[:n]+=np.einsum('iq,iqd->id',L['body_weight'],D[L['body_index']])
        V[starts[946]:]+=delta[f]
        V[a]+=delta[f][a2-starts[946]]
    return V
body=D[972]['pos']
def evaluate(V,M,detail=False):
    tally=np.zeros((13,len(L['faces']) if detail else 0))
    stats=intersections(V,T,N,r,labels,shared,zones,tally)
    v1,v2,v3=V[L['faces']].transpose(1,0,2)
    r1=np.cross(v2-v1,v3-v1)
    # LBS normals, compared only within the anatomical trunk frame.
    idx=(p[L['faces'],2].mean(1)>1194).astype('i')+(p[L['faces'],2].mean(1)>1063).astype('i')+1
    nref=np.einsum('nji,ni->nj',M[idx,:,:3],n0)
    ratio=np.linalg.norm(r1,axis=1)/np.linalg.norm(n0,axis=1)
    attr=[int(np.sum(np.sum(r1*nref,axis=1)<0)),ratio.min(),ratio.max(),int(np.sum(ratio<.1))]
    attr.append(float(np.linalg.norm(V[a]-V[a2],axis=1).max()))
    if np.array_equal(D[973]['anchor'][855:919],np.arange(384,448)):
        overlap=(V[starts[973]+855:starts[973]+919]-V[:64])@M[1,:3,2]
        attr.append(float(overlap.min()))
    else:raise ValueError('High-rise waistband loop changed')
    if detail:
        for i in range(len(tally)):
            if tally[i].sum():
                jj=np.argsort(tally[i])[-4:]
                print(names[i],stats[i].round(3),T[jj].tolist(),p[T[jj]].mean(1).round(1).tolist())
    return stats,attr
def test(path,workers=4):
    x=read(path)
    def run(i):
        return evaluate(frame(*x,i),x[0][i]),evaluate(frame(*x,i,raw=True),x[0][i])
    with ThreadPoolExecutor(workers)as pool:
        res=list(pool.map(run,range(len(x[0]))))
    S=np.array([v[0][0] for v in res]);Q=np.array([v[0][1] for v in res])
    print(path.stem,len(Q),np.sum(S[:,:,0]>0,axis=0),np.sum(Q[:,0]>0),Q[:,1].min().round(3),Q[:,2].max().round(3),flush=True)
    return [[path.stem,i+1,mode,*s.ravel(),*q] for i,result in enumerate(res) for mode,(s,q) in zip(['auto','raw'],result)]
sys.path.insert(0,str(root))
if __name__=='__main__':
    assert np.max(abs(p[a]-p[a2]))<.0005 and np.array_equal(ids[a],ids[a2]) and np.max(abs(w[a]-w[a2]))<1e-6
    evaluate(p,np.concatenate([np.tile(np.eye(3),(156,1,1)),np.zeros((156,3,1))],2),True)
    g=next(d for d in json.loads((root/'Model/Web/garments50.json').read_bytes())if d['name']=='Game_0975')
    for key in ('pos','weights','ids','anchors','body_weight','body_index','fade_index','fade_weight','faces'):
        assert np.array_equal(L[key].ravel(),g[key]),key
    signature=dict(model=src.meta['assetHash'],archive=hashlib.sha256((root/'Motion/Clips/full.gz').read_bytes()).hexdigest(),lining=hashlib.sha256((folder/'lining.npz').read_bytes()).hexdigest())
    paths=sorted((root/'Motion/Clips').glob('*.bin'))
    if len(sys.argv)>1:paths=[p for p in paths if p.stem in sys.argv[1:]]
    def inputs():
        pool=paths+[root/'Cache/Anatomy/Delta'/(x.stem+'.npz') for x in paths]
        pool.extend([root/'Cache/SolverOutput'/(x.stem+'-'+layer+'.gz') for x in paths if x.stem!='legacy' for layer in ('pose','collision')])
        pool.extend(root/q for q in ('Cache/Web/legacy-overlay.gz','Cache/SolverOutput/legacy-overlay.gz','Model/Web/character-static.glb.gz','Model/Web/garments50.json','Motion/Clips/full.gz','Motion/Clips/turn.gz','Cache/Web/full-contact.gz','Cache/Web/turn-contact.gz','Physics/Anatomy/body.npz','Physics/Anatomy/shorts.npz','Rig/seams50.json','Lining/lining.npz','Lining/fit50.npz'))
        return {q.relative_to(root).as_posix():hashlib.sha256(q.read_bytes()).hexdigest() for q in pool}
    checksums=inputs()
    rows=sum([test(p)for p in paths],[])
    assert checksums==inputs(),'Input changed while checking'
    if len(paths)==21:
        (folder/'inputs.sha256').write_text(''.join(h+'  '+q+'\n' for q,h in checksums.items()),'utf8')

    with (folder/('all.csv' if len(paths)==21 else 'sample.csv')).open('w',newline='')as file:
        writer=csv.writer(file);writer.writerow(['track','sample','mode']+[f'{n}_{m}'for n in names for m in ['pairs','sum_mm','peak_plane_mm','peak_segment_mm','shared_pairs']]+['opposed','min_area_ratio','max_area_ratio','under_10pct','max_seam_mm','min_hip_overlap_mm'])
        writer.writerows(rows)
    if len(paths)==21:
        from scipy.sparse.csgraph import connected_components
        from scipy.sparse import coo_matrix
        e=np.stack([L['faces'],np.roll(L['faces'],1,axis=1)],axis=-1).reshape(-1,2)
        ue,count=np.unique(np.sort(e,axis=1),return_counts=True,axis=0)
        assert count.max()==2 and len(np.unique(e,axis=0))==len(e)
        ncomp=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(n,n)),directed=False)[0]
        report=dict(hashes=signature,vertices=n,quads=len(L['quad']),triangles=len(L['tri']),anchors=len(a),boundaries=int((count==1).sum()),components=ncomp,nonmanifold=int((count>2).sum()),min_area_sqmm=float(np.linalg.norm(n0,axis=-1).min()/2))
        for mode in ('auto','raw'):
            results={}
            for label in ['all','wave','independent']+[p.stem for p in paths]:
                group=[s for s in rows if s[2]==mode and (label=='all' or (label=='independent' and s[0]!='legacy') or (label=='wave' and s[0]=='legacy' and 19<=s[1]<=84) or s[0]==label)]
                data=np.asarray([s[3:]for s in group])
                v=dict(n=len(data),overlap_mm=float(data[:,-1].min()),seam_mm=float(data[:,-2].max()),opposed=int((data[:,-6]>0).sum()),small=int((data[:,-3]>0).sum()),min_area_ratio=float(data[:,-5].min()),max_area_ratio=float(data[:,-4].max()))
                for i,name in enumerate(names):
                    peak=data[:,5*i+1]
                    j=int(np.argmax(peak))
                    v[name]=dict(hit=int((peak>0).sum()),peak_total_mm=float(peak[j]),worst=[group[j][0],group[j][1]]if peak[j]>0 else None)
                results[label]=v
            report[mode]=results
        (folder/'summary.json').write_text(json.dumps(report,indent=1),'utf8')


