"""Independent hand triangles vs complete diagnostic lower body, A and B only.
Report noncoplanar intersections and sample penetration separately from original QA.
"""
from readback import *
@njit
def tri_contacts(X,T,N,offset,strict_start,cap_id):
    B=refit(X,T,N)
    pairs=0;length=0.;pairs_full=0;length_full=0.;cap=0
    for i in range(offset,len(T)):
        a,b,c=T[i];j=0
        while j<len(N):
            skip=False
            for k in range(3):
                if min(X[a,k],X[b,k],X[c,k])>B[j,k+3] or max(X[a,k],X[b,k],X[c,k])<B[j,k]:skip=True;break
            if skip:
                j=N[j,0];continue
            for f in range(N[j,1],N[j,1]+N[j,2]):
                v,h,l,d=crossing(X,T,i,f)
                if l>0:
                    pairs+=1;length+=l
                    if i>=strict_start:pairs_full+=1;length_full+=l
                    for j0 in T[f]:
                        if j0==cap_id:cap+=1
            j+=1
    return pairs,length,pairs_full,length_full,cap
@njit
def support(X,t,n,hand,bones,wrist):
    b=refit(X,t,n)
    a=1.e9;c=1.e9;wa=0;wc=0;near2=0;near5=0;near_palm=0
    for j in hand:
        p=X[j];h=nearest(X,t,n,b,0,(p[0],p[1],p[2]))
        if h<=2:near2+=1
        if h<=5:near5+=1
        if bones[j]==wrist:
            if h<=2:near_palm+=1
            if h<a:a=h;wa=j
        elif h<c:c=h;wc=j
    return a,wa,c,wc,near2,near5,near_palm
def panel(t,tri,hand):
    member=np.isin(tri,hand).sum(1)
    edgecut=tri[member==2]
    strict=tri[member==3]
    ed=np.unique(np.sort(np.concatenate([strict[:,[0,1]],strict[:,[1,2]],strict[:,[2,0]]]),axis=1),axis=0)
    return np.ascontiguousarray(np.vstack((t,edgecut,strict)),np.int32),len(t)+len(edgecut),strict,ed
def run(src,dest):
    start=time.perf_counter()
    info=scene();body=info[-1]
    p,ids,w,tri,z=body
    bone=ids[np.arange(len(ids)),w.argmax(1)]
    t,n,ring,hand=palms.build(body)
    panels={s:panel(t,tri,h)for s,h in hand.items()}
    axes=np.r_[np.eye(3)+1.e-11,-np.eye(3)-1.e-11]
    prior={(r['clip'],r['stage'],int(r['frame']),r['side']):r for r in read(dest/'hands.csv')}
    rows=[]
    for k,centers in WINDOWS.items():
        frames=np.concatenate([np.arange(c-4,c+5)for c in centers]);mid=np.repeat(centers,9)
        arr=dict(np.load(record(src/(k+'.npz')),allow_pickle=False))
        for st,i,f,a,x,X in bodies(info,k,frames,arr):
            if st=='E0':continue
            H=np.vstack((X,X[ring].mean(0)))
            for side,label in enumerate('LR'):
                T,border,strict,edges=panels[label]
                pairs,l,pairs_all,l_all,cap=tri_contacts(H,T,n,len(t),border,len(X))
                m,wm,s,ws,c2,c5,mp=support(H,t,n,hand[label],bone,41+27*side)
                # Barycentres and edge midpoints only on triangles wholly beyond the hand mask.
                # AABB-traverse all noncoplanar crossings regardless of node sign.
                pts=np.vstack((H,H[strict].mean(1),H[edges].mean(1)))
                d,cnt,j=palms.probe(pts,t,n,np.arange(len(H),len(pts)),axes)
                prev=prior[k,st,f,label]
                depth=float(prev['depth_mm'])
                if d>depth:
                    key='face' if j-len(H)<len(strict) else 'edge'
                    ids0=strict[j-len(H)] if key=='face' else edges[j-len(H)-len(strict)]
                    witness=key+' '+' '.join(map(str,ids0))
                else:witness='node '+prev['deepest_vertex'] if depth>0 else ''
                rows.append(dict(clip=k,stage=st,frame=int(f),center=int(mid[i]),side=label,
                    pairs_majority=pairs,length_majority_mm=l,pairs_strict=pairs_all,length_strict_mm=l_all,closure_crossings=cap,
                    depth_node_mm=depth,depth_extra_mm=d,depth_max_mm=max(depth,d),witness=witness,extra_inside=cnt,
                    unsigned_wrist_weight_min_mm=m,wrist_weight_index=wm,unsigned_other_min_mm=s,other_index=ws,other_bone=int(bone[ws]),
                    nodes_near2=c2,nodes_near5=c5,wrist_weight_near2=mp))
        print(k,round(time.perf_counter()-start,2),'s',flush=True)
    assert len(rows)==252
    write(dest/'detail.csv',rows)
    for stage in ['A','B']:
        zz=[r for r in rows if r['stage']==stage]
        print(stage,'strict',sum(r['pairs_strict']>0 for r in zz),'any',sum(r['pairs_majority']>0 for r in zz),
              'closure',sum(r['closure_crossings'] for r in zz),'max',max(r['depth_max_mm']for r in zz))
    (dest/'detail.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,geometry=sha_inputs(),counts={k:[len(m[2]),len(m[3])]for k,m in panels.items()}),indent=1),encoding='utf8')
def sha_inputs():
    record(Path(__file__).resolve())
    return fingerprint()
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',default='data');ap.add_argument('--out',default='audit')
    a=ap.parse_args()
    src=P.parent/a.input;target=P/a.out
    assert src.resolve().parent==P.parent and target.resolve().parent==P and target.is_dir() and not (target/'detail.csv').exists()
    run(src,target)
