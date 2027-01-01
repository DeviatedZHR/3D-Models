"""E3 independent, read-only E0/A/B decoder. World mm, one-based frame IDs.
Windows must NOT be concatenated for temporal differences. No imports from solvers.
"""
from pathlib import Path
import os,sys,json,hashlib,csv,time,argparse
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
V49=ROOT/'V49';V48=ROOT/'V48'
if not __debug__:raise RuntimeError('Re-enable assertions')
sys.dont_write_bytecode=True
os.environ['NUMBA_CACHE_DIR']=str(P/'jit')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMBA_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
sys.path.insert(0,str(V48/'Quality'))
import numpy as np
from numpy.linalg import norm
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
import sections as qa
import base,palms
from geometry import refit,nearest,crossing
from numba import njit
assert Path(palms.probe._cache.cache_path).is_relative_to(P)
assert Path(refit._cache.cache_path).is_relative_to(P)
MOTION=V49/'Motion/Clips'
ANAT=V49/'Physics/Anatomy'
CACHE=V49/'Cache'
WINDOWS={k:([13] if k=='rise' else [19,64,117]) for k in ['seat','wrist','rise']}
HASHES={}
LABELS=[*qa.grp,*qa.extra]
def digest(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def record(path):
    k=path.relative_to(ROOT).as_posix()
    if k not in HASHES:HASHES[k]=digest(path)
    return path
def read(path):
    with record(path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(f,rows):
    with f.open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def fingerprint():
    for m in list(sys.modules.values()):
        path=getattr(m,'__file__','')
        if path and Path(path).is_relative_to(V48):record(Path(path))
    for k in ['Site/assets/full.json','Blind/hands.py','Motion/clips.json','Check/clips.json']:record(V48/k)
    record(V49/'Rig/rig156.json')
    record(Path(__file__).resolve())
    catalog={s[66:]:s[:64] for s in record(V49/'Baseline.sha256').read_text('utf-8-sig').splitlines() if s}
    for k,h in HASHES.items():
        if k.startswith('V49/') and k!='V49/Baseline.sha256':assert catalog[k[4:]]==h,k
        assert digest(ROOT/k)==h,k
    return HASHES
class Assets:
    def __truediv__(self,key):
        return record(V49/'Model/Web'/{'full.json':'static-full.json','model.json':'static-model.json','character.glb.gz':'character-static.glb.gz'}[key])
def scene():
    qa.model.A=qa.layers.site=qa.motion.site=base.site=palms.site=Assets()
    z=qa.model.load()
    assert np.array_equal(z['pivot'],qa.scan.pivot*1000)
    for p in ['body.npz','shorts.npz']:record(ANAT/p)
    q,meshes,ranges=qa.surfaces(ANAT)
    pack=qa.build(z,q)[0]
    return z,q,ranges,(*pack,*qa.sections(z,pack)),meshes['body']
def frozen(scene,k):
    z,q,ranges,_,_=scene
    path=record(MOTION/(k+'.bin'))
    n=path.stat().st_size//4368
    for part in ('pose','collision'):record(CACHE/'SolverOutput'/f'{k}-{part}.gz')
    record(CACHE/'Anatomy/Delta'/f'{k}.npz')
    anim,parts,tracks,_,_=qa.load48(z,dict(id=k,frames=n,folder=MOTION,fps=24),CACHE/'SolverOutput')
    assert parts is None
    D=qa.deltas(CACHE/'Anatomy',k,ranges,n);assert len(D)==2
    return anim,tracks,D
def evaluate(x,pack):
    g,vis=qa.eval_sections(x,*pack)
    assert g.shape[0]==len(LABELS) and vis.shape[1]==8
    v=vis[:,:,0].max(1)
    result=dict(pairs8=int(g[:8,0].sum()),risk8=float(v[:8].max()),risk7=float(v[[0,1,2,3,4,6,7]].max()))
    for j,k in enumerate(LABELS):
        result['pairs_'+k]=int(g[j,0]);result['length_'+k]=float(g[j,1]);result['plane_'+k]=float(g[j,2])
        result['risk_'+k]=float(v[j]);result['argView_'+k]=int(vis[j,:,0].argmax())
    return result
def validate_pair(data,stage,k,nv):
    key=stage+('_'+k if k else '')
    ix=data[key+'_idx'];d=data[key if k else key+'_dx']
    assert ix.ndim==1 and ix.dtype.kind in 'iu' and len(np.unique(ix))==len(ix)
    assert not len(ix) or (ix.min()>=0 and ix.max()<nv)
    assert d.shape==(len(data['frames']),len(ix),3) and d.dtype==np.int16,(key,d.shape,d.dtype)
    return ix,d
def bodies(info,k,frames,d):
    z,q,ranges,_,_=info
    orig,tracks,D=frozen(info,k)
    if d is not None:
        assert np.array_equal(d['frames'],frames)
        assert np.array_equal(d['anim_orig'],orig[frames-1])
        assert d['anim'].shape==(len(frames),156,7)
        assert np.array_equal(d['anim'][:,[0,1,101,103,109,111]],d['anim_orig'][:,[0,1,101,103,109,111]])
    for st in (['E0'] if d is None else ['E0','A','B']):
        a=orig[frames-1] if st!='B' else d['anim']
        assert np.isfinite(a).all() and abs(norm(a[:,:,:4],axis=-1)-1).max()<.001
        if st!='E0':
            ix,dx=validate_pair(d,st,'',len(z['p']))
            parts=[]
            for key,r in ranges.items():
                sel,vec=validate_pair(d,st,key,r.stop-r.start)
                parts.append((sel+r.start,vec))
        for i,(f,m) in enumerate(zip(frames,qa.matrices(a))):
            v=qa.skin(z['p'],z['ids'],z['w'],m);b=qa.skin(q[0],q[1],q[2],m)
            if st=='E0':qa.model.apply(v,tracks.get(f-1,[]));qa.shape(b,D,f-1)
            else:
                v[ix]+=dx[i]*.01
                for sel,vec in parts:b[sel]+=vec[i]*.01
            yield st,i,f,a,np.vstack((v,b)),b[ranges['body']]
def seams(z):
    t=z['collision'][0];p=z['p'];obj=z['obj']
    def boundary(k):
        ids=np.flatnonzero(obj==k)
        _,ix,lab=np.unique(np.round(p[ids]*.001,6),axis=0,return_index=True,return_inverse=True)
        assert np.array_equal(ids,np.arange(ids[0],ids[-1]+1))
        tri=lab.ravel()[t[obj[t[:,0]]==k]-ids[0]]
        edges=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
        edge,cnt=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        return ids[ix[edge[cnt==1]]]
    mapping={}
    for a,b,n in [(938,943,33),(939,943,35),(943,940,92),(943,937,42)]:
        u,v=boundary(a),boundary(b);ids=np.unique(v);sub=np.unique(u)
        dist,m=cKDTree(p[ids]).query(p[sub])
        match=dict(zip(sub[dist<.1],ids[m[dist<.1]]));edges={tuple(sorted(e)) for e in v}
        src=np.unique([e for e in u if all(i in match for i in e) and tuple(sorted(match[i] for i in e)) in edges])
        assert len(src)==n,(a,b,len(src),n)
        dst=np.array([match[i] for i in src])
        mapping[f'{a}_{b}']=src,dst
    return mapping
def seam_readback(x,mapping):
    result={}
    for label,(a,b) in mapping.items():
        d=norm(x[a]-x[b],axis=1)
        result['max_'+label]=d.max()
        result['p95_'+label]=np.percentile(d,95)
    return result

# Same geometry as V48/Blind/hands.py. No import of the analysis entry point, which creates Scratch.
def dot(a,b):return (a*b).sum(-1)
def axis(x,a,b):
    d=b-a;t=np.clip(dot(x-a,d)/np.maximum(1.e-12,dot(d,d)),0,1)
    return norm(x-a-d*t[...,None],axis=-1),t
def attach(X,T,p):
    a,b,c=X[T].transpose(1,0,2);u=b-a;v=c-a;w=p-a
    uu,uv,vv,wu,wv=dot(u,u),dot(u,v),dot(v,v),dot(w,u),dot(w,v)
    den=uu*vv-uv*uv
    s=(wu*vv-wv*uv)/np.maximum(den,1.e-12);t=(wv*uu-wu*uv)/np.maximum(den,1.e-12)
    h=np.c_[1-s-t,s,t]
    distance=np.where((den>1.e-10)&(h>=0).all(1),norm(p-(a+u*s[:,None]+v*t[:,None]),axis=1),np.inf)
    winner=distance.argmin();tr=T[winner];bary=h[winner];bestd=distance[winner]
    for j,(x,y) in enumerate([(a,b),(b,c),(c,a)]):
        r,l=axis(p,x,y);i=r.argmin()
        if r[i]<bestd:
            bestd=r[i];tr=T[i];bary=np.zeros(3);bary[j]=1-l[i];bary[(j+1)%3]=l[i]
    a,b,c=X[tr];nn=np.cross(b-a,c-a);nn/=max(1.e-12,norm(nn))
    return tr,bary,nn,bestd
@njit
def closest_hand(X,t,n,idx):
    b=refit(X,t,n)
    smallest=1e9;which=-1
    for j in idx:
        y=X[j];x=nearest(X,t,n,b,0,(y[0],y[1],y[2]))
        if x<smallest:smallest=x;which=j
    return smallest,which
@njit
def lower_crossings(X,T,N):
    B=refit(X,T,N)
    count=0;length=0.
    for i in range(len(T)):
        a,b,c=T[i]
        j=0
        while j<len(N):
            skip=False
            for k in range(3):
                if min(X[a,k],X[b,k],X[c,k])>B[j,k+3] or max(X[a,k],X[b,k],X[c,k])<B[j,k]:skip=True;break
            if skip:
                j=N[j,0];continue
            for f in range(max(i+1,N[j,1]),N[j,1]+N[j,2]):
                adjacent=False
                for v in T[f]:
                    if v==a or v==b or v==c:adjacent=True
                if not adjacent:
                    x,h,l,d=crossing(X,T,i,f)
                    if l>0:count+=1;length+=l
            j+=1
    return count,length

def maxrun(x):
    longest=run=0
    for v in x:run=run+1 if v else 0;longest=max(run,longest)
    return longest
def stats(z,key,mode):
    x=np.array([float(r[key]) for r in z if r[key]!=''])
    if not len(x):return ''
    return {'max':np.max,'sum':np.sum,'mean':np.mean,'p95':lambda x:np.percentile(x,95),'rms':lambda x:np.sqrt(np.mean(x*x))}[mode](x)
def hand_summary(rows):
    out=[]
    for k in sorted(set((r['clip'],r['stage'],r['center'],r['side']) for r in rows)):
        clip,st,c,side=k
        x=[r for r in rows if (r['clip'],r['stage'],r['center'],r['side'])==k]
        m=[r for r in x if r['pairMask']]
        d=np.array([r['depth_mm']for r in x])
        assert len(x)==9 and x[0]['frame']==c-4 and x[-1]['frame']==c+4
        z=dict(clip=clip,stage=st,center=c,side=side,center_depth=d[4],depth_peak=d.max(),peak_frame=x[np.argmax(d)]['frame'] if max(d)>0 else '',depth_mean=d.mean(),
            penetrating=int((d>0).sum()),deep_gt2=int((d>2).sum()),longest_gt0=maxrun(d>0),longest_gt1=maxrun(d>1),longest_gt2=maxrun(d>2),longest_gt2_s=maxrun(d>2)/24,
            lower_self=sum(r['lower_self_pairs']>0 for r in x),mask_pairs=len(m),
            slide_sum=stats(m,'tangentStep_mm','sum'),slide_mean=stats(m,'tangentStep_mm','mean'),slide_p95=stats(m,'tangentStep_mm','p95'),slide_peak=stats(m,'tangentStep_mm','max'),
            all_slide_sum=stats(x,'tangentStep_mm','sum'),nearest_max=stats(x,'clearance_mm','max'),unembedded_gt5=sum(r['clearance_mm']>5 for r in x),
            palm_to_panel_gap_max=stats(x,'distanceToThigh_mm','max'),palm_to_panel_gap_mean=stats(x,'distanceToThigh_mm','mean'))
        for key in ['input_offset_mm','input_step_mm','input_acc_mm','deviation_mm','speed_mm_s','accel_mm_s2','parent_length_err_mm','wrist_angle_to_input_deg','wrist_spin_deg_frame']:
            for md in ['max','rms']:z[key+'_'+md]=stats(x,key,md)
        z['wrist_path_mm']=stats(x,'speed_mm_s','sum')/24
        z['wrist_span_mm']=norm(np.ptp([[r['wristX_mm'],r['wristY_mm'],r['wristZ_mm']]for r in x],axis=0))
        out.append(z)
    return out
def read_hands(k,f,c,side,st,i,X,H,cfg,xprev,base_ref,orig,ref,a,arm,body_cross):
    # H is the lower body plus the diagnostic waist cap. X is the body without the cap.
    t,n,ring,hand,axes,panels=cfg
    wrist=41+27*side;thigh=101+8*side;label='LR'[side]
    d,cnt,j=palms.probe(H,t,n,hand[label],axes)
    near,who=closest_hand(H,t,n,hand[label]) if not cnt else (-d,j)
    p=a[i,:,4:].astype(float)*1e3
    palm=(p[wrist]+p[wrist+1])*.5
    tr,bary,unit,gap=attach(X,panels[side],palm)
    palm_axis,_=axis(palm,p[thigh],p[thigh+2]);wrist_axis,_=axis(p[wrist],p[thigh],p[thigh+2])
    input_delta=p[wrist]-orig[i,wrist,4:].astype(float)*1e3
    seat_delta=p[wrist]-base_ref[i,wrist,4:].astype(float)*1e3
    child,parent=arm[side]
    err=norm(p[child]-p[parent],axis=-1)-norm(orig[i,child,4:].astype(float)-orig[i,parent,4:].astype(float),axis=-1)*1000
    R=Rotation.from_quat(a[i,wrist,:4])
    ang=np.degrees((R*Rotation.from_quat(orig[i,wrist,:4]).inv()).magnitude())
    r=dict(clip=k,frame=f,center=c,stage=st,side=label,depth_mm=d,inside_vertices=cnt,deepest_vertex=j,clearance_mm=near,closest_vertex=who,
        lower_self_pairs=body_cross[0],lower_self_length=body_cross[1],distanceToThigh_mm=gap,targetPalmToAxis_mm=palm_axis,targetWristToAxis_mm=wrist_axis,
        sourceWristToAxis_mm=float(ref['sourceWristToAxis_mm']),sourcePalmToAxis_mm=float(ref['sourcePalmToAxis_mm']),
        wristX_mm=p[wrist,0],wristY_mm=p[wrist,1],wristZ_mm=p[wrist,2],deviation_mm=norm(seat_delta),input_offset_mm=norm(input_delta),
        parent_length_err_mm=np.max(np.abs(err)),wrist_angle_to_input_deg=ang,
        pairMask=int(ref['pairMask']) if f<c+4 else 0,relativeStep_mm='',tangentStep_mm='',speed_mm_s='',accel_mm_s2='',stepChange_mm='',input_step_mm='',input_acc_mm='',wrist_spin_deg_frame='')
    # Only an explicit next frame in the same window yields a motion observation.
    v=w=None
    if xprev is not None:
        prev,X0,U,T0,b0,n0,p0,deltaB,deltaS,v0,w0,R0=xprev
        assert f-prev['frame']==1 and prev['stage']==st and prev['center']==c
        drift=palm-U-b0@(X[T0]-X0[T0])
        v=p[wrist]-p0;w=input_delta-deltaB
        prev.update(relativeStep_mm=norm(drift),tangentStep_mm=norm(drift-n0*(n0@drift)),speed_mm_s=norm(v)*24,
            stepChange_mm=norm(seat_delta-deltaS),input_step_mm=norm(w),wrist_spin_deg_frame=np.degrees((R*R0.inv()).magnitude()))
        if v0 is not None:prev.update(accel_mm_s2=norm(v-v0)*576,input_acc_mm=norm(w-w0))
    return r,(r,X,palm,tr,bary,unit,p[wrist],input_delta,seat_delta,v,w,R)
def compare(rows,reference,hand=False):
    errors={};bad=[]
    for r in rows:
        if r['stage']!='E0':continue
        ref=reference[(r['clip'],r['frame'],r['side']) if hand else (r['clip'],r['frame'])]
        for key,value in r.items():
            if key in ('clip','side','frame','stage','pairMask','sourcePalmToAxis_mm','sourceWristToAxis_mm') or value=='' or key not in ref:continue
            delta=abs(float(value)-float(ref[key]))
            n,prior=errors.get(key,(0,0))
            errors[key]=(n+1,max(prior,delta))
            if delta>(1.e-6 if hand else 5.1e-8):bad.append((r['clip'],int(r['frame']),r.get('side',''),key,float(value),ref[key]))
    return dict(fields=sum(q[0] for q in errors.values()),max_error=max(q[1] for q in errors.values()),by_field=errors,failures=len(bad),examples=bad[:8])
def audit(baseline=False,folder='data',name='audit'):
    start=time.perf_counter();info=scene();z,q,ranges,pack,body=info
    t,n,ring,hand=palms.build(body)
    axes=np.r_[np.eye(3)+1.e-11,-np.eye(3)-1.e-11]
    panels=[]
    for s in (0,1):
        mask=np.isin(body[4],[3,10+s]);tri=body[3]
        panels.append(tri[mask[tri].all(1)])
    cfg=t,n,ring,hand,axes,panels
    rig=json.loads(record(V49/'Rig/rig156.json').read_bytes())
    arm=[]
    for i in [36,63]:
        ind=np.arange(i,i+27)
        arm.append((ind,np.array([rig[j]['parent'] for j in ind])))
    mapping=seams(z)
    refhands={(r['clip'],int(r['frame']),r['side']):r for r in read(V48/'Blind/hands.csv')}
    refrisk={(r['clip'],int(r['F'])):r for r in read(V48/'Quality/layerFrames.csv') if r['version']=='48' and r['clip'] in WINDOWS}
    hands=[];risks=[];gaps=[];clock={}
    for k,centers in WINDOWS.items():
        tick=time.perf_counter()
        frames=np.concatenate([np.arange(c-4,c+5)for c in centers]);mid=np.repeat(centers,9)
        arr=None if baseline else dict(np.load(record(P.parent/folder/(k+'.npz')),allow_pickle=False))
        previous=[None,None]
        orig=np.fromfile(record(MOTION/(k+'.bin')),'<f4').reshape(-1,156,7)[frames-1]
        base_ref=np.fromfile(record(MOTION/(('seat' if k=='wrist' else k)+'.bin')),'<f4').reshape(-1,156,7)[frames-1]
        for st,i,f,a,x,X in bodies(info,k,frames,arr):
            c=mid[i]
            if f==c-4:previous=[None,None]
            key=dict(clip=k,frame=int(f),stage=st,center=int(c))
            risks.append(dict(**key,**evaluate(x,pack)))
            gaps.append(dict(**key,**seam_readback(x,mapping)))
            H=np.vstack((X,X[ring].mean(0)))
            body_cross=lower_crossings(H,t,n)
            for side in (0,1):
                ref=refhands[k,f,'LR'[side]]
                origin=refhands['seat' if k=='wrist' else k,f,'LR'[side]]
                assert origin['pairMask']==ref['pairMask']
                r,previous[side]=read_hands(k,int(f),int(c),side,st,i,X,H,cfg,previous[side],base_ref,orig,ref,a,arm,body_cross)
                hands.append(r)
        clock[k]=time.perf_counter()-tick
        print(k,round(clock[k],2),'s',flush=True)
    assert len(risks)==(63 if baseline else 189) and len(hands)==len(risks)*2
    err1=compare(hands,refhands,True);err2=compare(risks,refrisk)
    print('E0 reference check',[(e['fields'],e['max_error'],e['failures'],e['examples'][:1])for e in (err1,err2)],flush=True)
    meta=dict(seconds=time.perf_counter()-start,clip_seconds=clock,windows=WINDOWS,window_radius=4,mask='V48/Blind pairMask; final step at every window excluded',hands=err1,risk=err2,sha256=fingerprint())
    dest=P/name;assert dest.resolve().parent==P and not dest.exists()
    dest.mkdir()
    for fn,rows in [('hands',hands),('hand_summary',hand_summary(hands)),('risk',risks),('seams',gaps)]:write(dest/(fn+'.csv'),rows)
    (dest/'validation.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1,default=lambda z:z.item(),allow_nan=False),encoding='utf8')
    assert not err1['failures'] and not err2['failures']
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--baseline',action='store_true')
    ap.add_argument('--input',default='data')
    ap.add_argument('--out',default='audit')
    a=ap.parse_args()
    audit(a.baseline,a.input,a.out)
