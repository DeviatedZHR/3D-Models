"""Read-only E3.1 hand, forearm, garment and seam audit. Each invocation is one stage."""
from decoder import *
import traceback
def bodies(info,clip,st):
    z,q,ranges,_,_=info
    frames=np.arange(1,FRAMES[clip]+1)
    if st=='A':
        orig,tr,ad=frozen(info,clip)
        a=orig
    else:
        path=record(P.parent/'pack'/f'{clip}_{st}.npz')
        with np.load(path,allow_pickle=False) as src:d={k:src[k] for k in ['frames','anim_orig','anim','B_idx','B_dx','B_body_idx','B_body','B_shorts_idx','B_shorts']}
        orig=np.fromfile(record(MOTION/(clip+'.bin')),'<f4').reshape(-1,156,7)
        assert np.array_equal(d['frames'],frames)
        assert np.array_equal(d['anim_orig'],orig)
        a=d['anim']
        fixed=list(range(37))+[63]+list(range(90,156))
        assert np.array_equal(a[:,fixed],orig[:,fixed])
        ix,dx=validate_pair(d,'B','',len(z['p']))
        parts=[]
        for key,r in ranges.items():
            sel,vec=validate_pair(d,'B',key,r.stop-r.start)
            parts.append((sel+r.start,vec))
    assert a.shape==orig.shape==(len(frames),156,7)
    assert np.isfinite(a).all() and abs(norm(a[:,:,:4],axis=-1)-1).max()<.001
    for i,m in enumerate(qa.matrices(a)):
        v=qa.skin(z['p'],z['ids'],z['w'],m);b=qa.skin(q[0],q[1],q[2],m)
        if st=='A':
            qa.model.apply(v,tr.get(i,[]));qa.shape(b,ad,i)
        else:
            v[ix]+=dx[i]*.01
            for sel,vec in parts:b[sel]+=vec[i]*.01
        yield i,a,orig,np.vstack((v,b)),b[ranges['body']]
def trace(a,b,j,lo=1,hi=None):
    def info(m):
        x=m[lo-1:hi,j,4:].astype(float)*1000
        v=np.diff(x,axis=0)*24
        s=norm(v,axis=1)
        return x,v,s
    x,v,s=info(a);y,u,r=info(b)
    off=norm(y-x,axis=1)
    return dict(lo=lo,hi=lo+len(s),peak_offset_mm=max(off),offset_rms_mm=np.sqrt(np.mean(off**2)),offset_argmax=int(off.argmax())+lo,
        path_in_mm=s.sum()/24,path_out_mm=r.sum()/24,max_step_change_mm=norm(u-v,axis=1).max()/24,
        input_peak_mm_s=s.max(),peak_mm_s=r.max(),input_peak_frame=int(s.argmax())+lo,peak_frame=int(r.argmax())+lo,
        delta_peak=int(r.argmax())-int(s.argmax()),corr=np.corrcoef(s,r)[0,1] if min(s.std(),r.std())>1.e-8 else '',
        max_accel_mm_s2=norm(np.diff(u,axis=0),axis=1).max()*24,velocity_error_rms_mm_s=np.sqrt(np.mean(norm(u-v,axis=1)**2)))
def peaks(rows,keys):
    results={}
    for key in keys:
        seq=np.array([r[key] for r in rows]);m=seq.argmax()
        results[key]=dict(max=seq[m],peak_frame=rows[m]['frame'],sum=seq.sum(),gt0=(seq>0).sum(),gt1=(seq>1).sum(),gt2=(seq>2).sum(),
            longest_gt0=maxrun(seq>0),longest_gt1=maxrun(seq>1),longest_gt2=maxrun(seq>2))
    return results
def meta_summary(hands,risks,gaps):
    arm={}
    for label in ('L','R','any'):
        seq=[r for r in hands if r['side']==label or label=='any']
        keys=['depth_mm','forearm_depth_mm','wrist_band_depth_mm','pairs_strict','forearm_pairs_strict','forearm_trunk_pairs','distal_pairs','lower_self_pairs','closure_crossings','forearm_cap_crossings','distal_cap_crossings']
        if label=='any':
            seq=[dict(frame=i//2+1,**{k:max(seq[i][k],seq[i+1][k])for k in keys}) for i in range(0,len(seq),2)]
        z=arm[label]=peaks(seq,keys)
        if label=='any':continue
        for key in ['clearance_mm','forearm_clearance_mm','unsigned_wrist_weight_min_mm']:
            vals=np.array([r[key]for r in seq])
            z[key]=dict(min=vals.min(),at=int(vals.argmin())+1,near_nonembedded_2=((vals>=0)&(vals<=2)).sum())
        z['pairMask']=dict(count=sum(r['pairMask']for r in seq),sum_mm=sum(r['tangentStep_mm']for r in seq if r['pairMask']))
    risk={}
    for key in ['risk8','risk7']+['risk_'+label for label in LABELS]:
        v=np.array([r[key]for r in risks])
        risk[key]=dict(peak=v.max(),at=int(v.argmax())+1,ge12=(v>=12).sum(),ge40=(v>=40).sum(),p95=np.percentile(v,95))
        if key.startswith('risk_'):
            p=np.array([r['pairs_'+key[5:]]for r in risks])
            risk[key].update(intersect=(p>0).sum(),pairs=p.sum())
    return dict(contact=arm,risk=risk,seams=peaks(gaps,[k for k in gaps[0]if k.startswith('max_')]))
def payload(data):
    return json.dumps(data,ensure_ascii=False,indent=1,default=lambda z:z.item(),allow_nan=False)
def run(clip,stage,dest):
    start=time.perf_counter()
    record(Path(__file__).resolve())
    info=scene();z,q,ranges,pack,body=info
    p,ids,w,tri,region=body
    bone=ids[np.arange(len(ids)),w.argmax(1)]
    t,n,ring,hand=palms.build(body)
    axes=np.r_[np.eye(3)+1.e-11,-np.eye(3)-1.e-11]
    trunk=tri[np.isin(region[tri],[1,2]).all(1)]
    order,N,_=palms.build_forest(p,trunk,np.zeros(len(trunk),'i'))
    trunk=trunk[order]
    panels=[];masks={};trees={};foretrunk={}
    rig=json.loads(record(V49/'Rig/rig156.json').read_bytes())
    limbs=[]
    for side,label in enumerate('LR'):
        idx=np.arange(36+27*side,63+27*side)
        limbs.append((idx,np.array([rig[j]['parent']for j in idx])))
        panels.append(tri[np.isin(region[tri],[3,10+side]).all(1)])
        fore=np.flatnonzero(region==6+side)
        band=np.setdiff1d(np.flatnonzero(region==8+side),hand[label])
        mask=masks[label]=dict(hand=hand[label],forearm=fore,wrist_band=band,distal=np.union1d(fore,np.flatnonzero(region==8+side)))
        trees[label]={k:panel(t,tri,pts) for k,pts in mask.items() if k!='wrist_band'}
        foretrunk[label]=panel(trunk,tri,fore)
    counts={j:{k:len(x) for k,x in masks[j].items()}for j in 'LR'}
    cfg=t,n,ring,hand,axes,panels
    refhands={(r['clip'],int(r['frame']),r['side']):r for r in read(V48/'Blind/hands.csv')if r['clip']==clip}
    refrisk={(r['clip'],int(r['F'])):r for r in read(V48/'Quality/layerFrames.csv') if r['version']=='48' and r['clip']==clip}
    mapping=seams(z)
    hands=[];risks=[];gaps=[];previous=[None,None]
    for i,a,orig,x,X in bodies(info,clip,stage):
        f=i+1
        key=dict(clip=clip,frame=f,stage=stage)
        risks.append(dict(**key,**evaluate(x,pack)))
        gaps.append(dict(**key,**seam_readback(x,mapping)))
        H=np.vstack((X,X[ring].mean(0)))
        body_cross=lower_crossings(H,t,n)
        for side,label in enumerate('LR'):
            ref=refhands[clip,f,label]
            r,previous[side]=read_hands(clip,f,side,stage,i,X,H,cfg,previous[side],orig,orig,ref,a,limbs,body_cross)
            m,wm,s,ws,c2,c5,mp=support(H,t,n,hand[label],bone,41+27*side)
            r.update(unsigned_wrist_weight_min_mm=m,wrist_weight_index=wm,unsigned_other_min_mm=s,other_index=ws,
                other_bone=int(bone[ws]),nodes_near2=c2,nodes_near5=c5,wrist_weight_near2=mp)
            for name in ['forearm','wrist_band']:
                idx=masks[label][name]
                d,cnt,j=palms.probe(H,t,n,idx,axes)
                near,who=closest_hand(H,t,n,idx) if not cnt else (-d,j)
                r.update({name+'_'+k:v for k,v in dict(depth_mm=d,inside_vertices=cnt,deepest_vertex=j,clearance_mm=near,closest_vertex=who).items()})
            for name,(T,border) in trees[label].items():
                pm,lm,ps,ls,cap=tri_contacts(H,T,n,len(t),border,len(X))
                if name=='hand':r.update(pairs_majority=pm,length_majority_mm=lm,pairs_strict=ps,length_strict_mm=ls,closure_crossings=cap)
                elif name=='forearm':r.update(forearm_pairs_majority=pm,forearm_length_majority_mm=lm,forearm_pairs_strict=ps,forearm_length_strict_mm=ls,forearm_cap_crossings=cap)
                else:r.update(distal_pairs=ps,distal_length_mm=ls,distal_cap_crossings=cap)
            T,border=foretrunk[label]
            pm,lm,ps,ls,cap=tri_contacts(H,T,N,len(trunk),border,len(X))
            r.update(forearm_trunk_pairs=ps,forearm_trunk_length_mm=ls)
            hands.append(r)
        if f==1 or f%50==0:print(clip,stage,f,round(time.perf_counter()-start,2),'s',flush=True)
    assert len(risks)==FRAMES[clip] and len(hands)==2*len(risks)
    err1=compare(hands,refhands,True);err2=compare(risks,refrisk)
    traj=[]
    for side,label in enumerate('LR'):
        for joint,j in [('elbow',39+27*side),('wrist',41+27*side)]:
            for lo,hi in [(1,None)]+([(9,17)] if clip=='rise' else [(15,23),(60,68),(113,121)]):
                traj.append(dict(clip=clip,stage=stage,side=label,joint=joint,**trace(orig,a,j,lo,hi)))
    for name,rows in [('hands',hands),('risk',risks),('seams',gaps),('trajectory',traj)]:write(dest/(name+'.csv'),rows)
    out=meta_summary(hands,risks,gaps)
    out.update(clip=clip,stage=stage,frames=len(risks),seconds=time.perf_counter()-start,vertices=counts,reference_hands=err1,reference_risk=err2,sha256=fingerprint())
    with (dest/'summary.json').open('x',encoding='utf8')as fp:fp.write(payload(out))
    print(clip,stage,'QA',round(out['seconds'],2),'s',err1['fields'],err2['fields'],'cross-check failures',err1['failures'],err2['failures'],flush=True)
    print(payload(out['contact']['any']['depth_mm']))
    assert not err1['failures'] and not err2['failures']
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('clip',choices=FRAMES)
    ap.add_argument('stage',choices=['A','C','C1'])
    ap.add_argument('--out')
    a=ap.parse_args()
    dest=P/(a.out or a.clip+'_'+a.stage)
    assert dest.resolve().parent==P
    dest.mkdir()
    try:run(a.clip,a.stage,dest)
    except BaseException:
        with (dest/'first-error.txt').open('x',encoding='utf8')as f:f.write(traceback.format_exc())
        raise

