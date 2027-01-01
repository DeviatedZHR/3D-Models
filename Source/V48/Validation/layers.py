"""Layered WebGL geometry in three modes, without filtering inconvenient frames."""
from motion import *
from sight import cameras,raster,angles,view_labels,W,H,step,build_views
from geometry import evaluate,cloth
from selfcheck import collisions
import rig
feetwares=[959,960,961,962,963,964]
all_body=[844,848,849,1559,1800,1849]
# Arrays 0..10 preserve the V46 protocol ordering. Further groups separate new regions.
groups=model.GROUPS+[
 ('upper_main',[1559],model.C),('arm_main',[1800],model.C),
 ('body_sleeves',all_body,[935,936,938,939,941,942]),
 ('body_shoes',[849,1849],feetwares),('body_shorts',all_body,[850]),
 ('hand_leg',[844,848],[849]),('hand_shorts',[844,848],[850]),
 ('lower_white',[849],[946]),('shorts_white',[850],[946]),('distal_main',[1849],model.C)]
grp=[g[0] for g in groups]
def make_tags(z,q):
    # Give all triangles exactly one label. Preserve original hand mask distances.
    p,i,w,t,r=q
    ztag=tag_faces(t,r)
    label=np.full(len(t),1559,'i')
    label[np.isin(ztag,[4,5,6,7,8,9])]=1800
    for k,b,side in [(848,41,'L'),(844,68,'R')]:
        rig_names=[v['name']for v in json.loads((site/'full.json').read_bytes())['rig']]
        base=pivot[b]*1000
        middle=pivot[rig_names.index('DEF-Finger_Middle1.'+side)]*1000
        d=middle-base
        dist=(p-base)@(d/np.linalg.norm(d))
        yes=(np.isin(r,[8 if k==848 else 9])&(dist>15))
        label[yes[t].sum(1)>=2]=k
    C=p[t].mean(1)
    lower=np.isin(ztag,[3,10,11,12,13,14,15])
    label[lower]=1849
    label[lower&(C[:,2]>=466.)&(C[:,2]<=946.03)]=849
    label[ztag==16]=850
    assert set(label)==set(all_body+[850]),np.unique(label)
    return label
def build(z,q):
    old=z['collision'][0]
    ids=z['obj'][old[:,0]]
    keep=~np.isin(ids,removed)
    n=len(z['p'])
    t=np.vstack((old[keep],q[3]+n)).astype('i')
    names=np.r_[ids[keep],make_tags(z,q)]
    names[np.isin(names,[538,539])]=1001
    labels=names.copy()
    valid=set(sum([a+b for _,a,b in groups],[]))
    labels[~np.isin(labels,list(valid))]=0
    p=np.vstack((z['p'],q[0]))
    rows,nodes,roots=build_forest(p,t,labels)
    T=t[rows]
    eyes=z['collision'][4];axes=z['collision'][5]
    pairs=[];indices=[]
    for j,(name,first,second)in enumerate(groups):
        for u in first:
            for v in second:
                if name=='overlap' and u>=v:continue
                lo=len(indices)
                probe=name=='hand_leg'
                if probe:
                    ids=np.unique(t[labels==u])
                    indices.extend(ids)
                pairs.append((roots[v] if probe else roots[u],roots[u] if probe else roots[v],j,0,int(probe),lo,len(indices)))
    primary=T,nodes,np.array(pairs,'i'),np.ones(len(T),bool),eyes,axes,np.array(indices,'i'),len(groups)
    first=n+int(np.sum(q[4]!=16))
    view=build_views(p,t,names,old[z['obj'][old[:,0]]==850],n,first)
    mats={}
    oldlabels=z['obj'][old[:,0]]
    for k,which in [('white',[946]),('coat',[940,944]),('arms',[938,939,941,942])]:
        tri=old[np.isin(oldlabels,which)]
        A,B,C=z['p'][tri].transpose(1,0,2)
        ok=np.linalg.norm(np.cross(B-A,C-A),axis=1)>1.e-10
        tri=tri[ok].astype('i')
        mats[k]=rig.stats_q((z['p'],None,None,tri,None))
    mask=np.isin(names,[940,944,946])
    rr,nh,ro=build_forest(p,t[mask],names[mask])
    tri=t[mask][rr]
    _,inv=np.unique(p.round(3),axis=0,return_inverse=True)
    self_t=tri,inv.ravel()[tri],nh,np.array([ro[k]for k in (940,944,946)],'i')
    return primary,view,first,mats,self_t
def process(key,c,z,q,ranges,config,folder,workers=6,frames=None,fast=False,baseline=False):
    started=time.perf_counter()
    anim,parts,tracks,source,fit_info=get_motion(z,c)
    n=len(anim);m=matrices(anim)
    origin,cam=cameras(anim)
    root=Q/'Anatomy'
    D={} if baseline else deltas(root,key,ranges,n)
    if not D and not baseline and 'Trial' not in str(folder):raise FileNotFoundError('new body cache required '+key)
    paths=[root/'body.npz',root/'shorts.npz']
    if D:paths.append(root/'Delta'/(key+'.npz'))
    for path in paths:source[path.name]=sha(path)
    pack,view,cut,materials,self_t=config
    first=len(z['p'])
    def one(i):
        M=m[i]
        p=fit(z['p'],parts,i)
        v=skin(p,z['ids'],z['w'],M)
        base=v.copy()
        model.apply(v,tracks.get(i,[]))
        b=shape(skin(q[0],q[1],q[2],M),D,i)
        x=np.vstack((v,b))
        ro=raster(x,*view,origin[i],cam[i],W,H,step,cut)
        disp=np.linalg.norm(v-base,axis=1)
        row={'peakDelta':disp.max(),'peakObj':z['obj'][disp.argmax()]}
        for label,(t,norm,adj,e,L)in materials.items():
            scores=cloth(v,t,M,z['ids'],z['w'],norm,adj)+rig.measure_shape(v,t,norm,e,L)
            row.update({label+'_'+a:b for a,b in zip(rig.SCORES,scores)})
        if fast:return row,ro,None,None
        for k,vals in zip((940,944,946),collisions(x,*self_t)):
            row['self'+str(k)+'_pairs']=int(vals[0])
            row['self'+str(k)+'_mm']=vals[1]
        geo,vis=evaluate(x,*pack)
        return row,ro,geo,vis
    fr=np.arange(n) if not frames else np.asarray(frames)-1
    assert min(fr)>=0 and max(fr)<n
    with ThreadPoolExecutor(workers) as pool:
        rows=[one(fr[0]),*pool.map(one,fr[1:])]
    for p in paths:assert sha(p)==source[p.name],'Body input changed'
    if key!='legacy':
        packpath=site/'lab' if c['folder']==Q/'Motion' else c['folder']/'lab'
        for layer in ('pose','collision'):
            p=packpath/(key+'-'+layer+'.gz')
            assert sha(p)==source[p.name],'Garment input changed'
    dest=folder/('Fast'if fast else 'Layers')
    dest.mkdir(exist_ok=True,parents=True)
    columns={k:np.array([r[0][k] for r in rows])for k in rows[0][0]}
    proj=np.array([r[1] for r in rows])
    data={'source':json.dumps(source),'frames':fr+1,'projections':proj,'angles':angles,'viewlabels':view_labels,
          'groups':grp,'mode':('LBS' if baseline else 'auto'),'cloth':len(tracks)}
    description=[]
    if not fast:
        geo=np.array([r[2]for r in rows]);vis=np.array([r[3]for r in rows])
        data.update(geometry=geo,visibility=vis)
        description=[int((geo[:,:8,0].sum(1)>0).sum()),int((vis[:,:8,:,0].max((1,2))>=12).sum()),'bodyShorts',int((geo[:,15,0]>0).sum()),int((vis[:,15,:,0].max(1)>=12).sum())]
    np.savez_compressed(dest/(key+'.npz'),**data,**columns)
    if fit_info is not None:(dest/'legacy-fit.json').write_text(json.dumps(fit_info,indent=1),'utf8')
    target=proj[:,1].sum(0);allviews=proj.sum((0,1));rear=proj[:,-1].sum(0)
    report=[100*target[5]/target[4],100*target[20]/target[19],100*allviews[3]/allviews[0],100*rear[3]/rear[0]]
    print(key,len(fr),round(time.perf_counter()-started,2),'coverage/target/show/rear',np.round(report,3),'intersections',description,
          'ROI uncovered',allviews[9],allviews[10],'clip',int(allviews[13]),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('clips',nargs='+')
    ap.add_argument('--out',type=Path,default=P/'Results')
    ap.add_argument('--workers',type=int,default=6)
    ap.add_argument('--frames',nargs='+',type=int)
    ap.add_argument('--fast',action='store_true')
    ap.add_argument('--lbs',action='store_true')
    args=ap.parse_args()
    z=model.load()
    q,files,ranges=surfaces(Q/'Anatomy')
    config=build(z,q)
    for k in args.clips:
        for key,c in clips().items():
            if key==k or k=='main' and key not in ['legacy','reach','squat','twist','pivot'] or k=='stress' and key in ['reach','squat','twist']:
                process(key,c,z,q,ranges,config,args.out,args.workers,args.frames,args.fast,args.lbs)

